"""Pure data structures for the scheduling engine.

Framework-independent: NO FastAPI / SQLAlchemy imports. The service layer maps DB rows
into these, runs the engine, and maps the result back.

Time model (ADR-0004): the week is DAYS x BLOCKS_PER_DAY = 20 block-slots. Each block is
HOURS_PER_BLOCK consecutive lesson hours. A class needs exactly 20 blocks (40 hours), so
blocks map one-to-one onto slots.
"""

from dataclasses import dataclass

DAYS = 5
BLOCKS_PER_DAY = 4
TOTAL_BLOCKS = DAYS * BLOCKS_PER_DAY  # 20
HOURS_PER_BLOCK = 2


@dataclass(frozen=True)
class Slot:
    """One 2-hour block position in the week (frozen so it is hashable)."""

    day: int  # 0 .. DAYS - 1
    block: int  # 0 .. BLOCKS_PER_DAY - 1


@dataclass(frozen=True)
class Teacher:
    id: int
    subject_id: int
    grade_group_id: int | None  # None => FREE subject, may teach any kademe
    max_blocks: int  # weekly capacity in blocks (max_hours // HOURS_PER_BLOCK)


@dataclass(frozen=True)
class Course:
    """A (class, subject) demand from the curriculum, measured in blocks."""

    subject_id: int
    blocks: int  # weekly_hours // HOURS_PER_BLOCK


@dataclass(frozen=True)
class SchoolClass:
    id: int
    grade_group_id: int
    courses: tuple[Course, ...]


@dataclass(frozen=True)
class Problem:
    """Everything the engine needs to produce a timetable."""

    classes: tuple[SchoolClass, ...]
    teachers: tuple[Teacher, ...]


@dataclass(frozen=True)
class Placement:
    """One scheduled block: `class_id` studies `subject_id` (taught by `teacher_id`)
    in `slot`."""

    class_id: int
    subject_id: int
    teacher_id: int
    slot: Slot


@dataclass(frozen=True)
class Solution:
    placements: tuple[Placement, ...]


@dataclass(frozen=True)
class Violation:
    """A single broken rule: the constraint code (e.g. "C5") + a human-readable reason."""

    code: str
    message: str
