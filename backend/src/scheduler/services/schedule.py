"""Schedule generation for a school: DB -> engine -> DB.

Runs the solver over one school's data and persists the result. Each engine block is a
2-hour block, so it expands into HOURS_PER_BLOCK consecutive ScheduleEntry rows.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from scheduler.engine.solver import solve
from scheduler.engine.types import HOURS_PER_BLOCK, Placement
from scheduler.models import Schedule, ScheduleEntry, ScheduleStatus, School
from scheduler.services.errors import NotFoundError
from scheduler.services.schedule_mapper import build_problem


class ScheduleService:
    def __init__(self, session: Session) -> None:
        self.session = session

    def generate(self, school_id: int) -> Schedule:
        self._ensure_school(school_id)
        solution = solve(build_problem(self.session, school_id))

        if solution is None:
            schedule = Schedule(school_id=school_id, status=ScheduleStatus.INFEASIBLE)
            self.session.add(schedule)
            self.session.commit()
            self.session.refresh(schedule)
            return schedule

        schedule = Schedule(school_id=school_id, status=ScheduleStatus.OK)
        self.session.add(schedule)
        self.session.flush()  # need schedule.id for the entries
        self.session.add_all(_entries_for(schedule.id, solution.placements))
        self.session.commit()
        self.session.refresh(schedule)
        return schedule

    def get(self, school_id: int, schedule_id: int) -> Schedule:
        schedule = self.session.scalar(
            select(Schedule).where(Schedule.id == schedule_id, Schedule.school_id == school_id)
        )
        if schedule is None:
            raise NotFoundError(f"Schedule {schedule_id} not found")
        return schedule

    def entries(self, school_id: int, schedule_id: int) -> list[ScheduleEntry]:
        self.get(school_id, schedule_id)  # 404 if not this school's schedule
        return list(
            self.session.scalars(
                select(ScheduleEntry).where(ScheduleEntry.schedule_id == schedule_id)
            )
        )

    def _ensure_school(self, school_id: int) -> None:
        if self.session.get(School, school_id) is None:
            raise NotFoundError(f"School {school_id} not found")


def _entries_for(schedule_id: int, placements: tuple[Placement, ...]) -> list[ScheduleEntry]:
    entries: list[ScheduleEntry] = []
    for p in placements:
        for period in _periods_for_block(p.slot.block):
            entries.append(
                ScheduleEntry(
                    schedule_id=schedule_id,
                    school_class_id=p.class_id,
                    day=p.slot.day + 1,  # engine days are 0-based, the DB is 1-based
                    period=period,
                    subject_id=p.subject_id,
                    teacher_id=p.teacher_id,
                )
            )
    return entries


def _periods_for_block(block: int) -> range:
    """Block b -> its HOURS_PER_BLOCK consecutive 1-based periods."""
    return range(block * HOURS_PER_BLOCK + 1, (block + 1) * HOURS_PER_BLOCK + 1)
