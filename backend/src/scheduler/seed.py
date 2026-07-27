"""Seed the database with a consistent, feasible dataset (US-A4, see ADR-0002).

Run:  uv run python -m scheduler.seed
Idempotent: does nothing if the database already contains grade groups.

The teacher pool is *sized* here (how many teachers of each branch/kademe), not
*assigned* to classes — assignment is the engine's job (K2). The sizing follows the
feasibility logic from ADR-0002: a teacher covers whole classes only, capped at
`max_hours`, so `teachers = ceil(num_classes / (max_hours // weekly_hours))`.
"""

import math

from sqlalchemy import select

from scheduler.core.db import SessionLocal
from scheduler.models import (
    CurriculumEntry,
    GradeGroup,
    SchoolClass,
    Subject,
    SubjectKind,
    Teacher,
)

MAX_HOURS = 24
SECTIONS = ("A", "B", "C")

GRADE_GROUPS = (
    {"name": "İlkokul", "min_grade": 1, "max_grade": 4},
    {"name": "Orta+Lise", "min_grade": 5, "max_grade": 12},
)

# subject name -> kind (CORE = kademe-locked, FREE = any kademe)
SUBJECTS: dict[str, SubjectKind] = {
    "Türkçe": SubjectKind.CORE,
    "Matematik": SubjectKind.CORE,
    "İngilizce": SubjectKind.CORE,
    "Fen Bilgisi": SubjectKind.CORE,
    "Hayat Bilgisi": SubjectKind.CORE,
    "Resim": SubjectKind.FREE,
    "Müzik": SubjectKind.FREE,
    "Beden Eğitimi": SubjectKind.FREE,
    "Satranç": SubjectKind.FREE,
}

# grade-group name -> {subject name: weekly hours}  (each column sums to 40)
CURRICULUM: dict[str, dict[str, int]] = {
    "İlkokul": {
        "Türkçe": 10,
        "Matematik": 10,
        "İngilizce": 8,
        "Hayat Bilgisi": 4,
        "Resim": 2,
        "Müzik": 2,
        "Beden Eğitimi": 2,
        "Satranç": 2,
    },
    "Orta+Lise": {
        "Türkçe": 10,
        "Matematik": 10,
        "İngilizce": 8,
        "Fen Bilgisi": 4,
        "Resim": 2,
        "Müzik": 2,
        "Beden Eğitimi": 2,
        "Satranç": 2,
    },
}


_FIRST_NAMES = (
    "Ahmet",
    "Ayşe",
    "Mehmet",
    "Fatma",
    "Mustafa",
    "Zeynep",
    "Ali",
    "Elif",
    "Hasan",
    "Emine",
    "Hüseyin",
    "Hatice",
)
_LAST_NAMES = ("Yılmaz", "Kaya", "Demir", "Şahin", "Çelik", "Aydın", "Arslan", "Doğan")


def _teacher_name(index: int) -> str:
    return f"{_FIRST_NAMES[index % len(_FIRST_NAMES)]} {_LAST_NAMES[index // len(_FIRST_NAMES)]}"


def teachers_needed(num_classes: int, weekly_hours: int, max_hours: int = MAX_HOURS) -> int:
    """Minimum teachers for `num_classes` classes, each taking `weekly_hours`."""
    classes_per_teacher = max_hours // weekly_hours
    return math.ceil(num_classes / classes_per_teacher)


def seed(session) -> None:
    if session.scalar(select(GradeGroup).limit(1)) is not None:
        print("Database already seeded — skipping.")
        return

    groups = {g["name"]: GradeGroup(**g) for g in GRADE_GROUPS}
    subjects = {name: Subject(name=name, kind=kind) for name, kind in SUBJECTS.items()}
    session.add_all([*groups.values(), *subjects.values()])
    session.flush()  # assign primary keys so we can reference them below

    for group_name, entries in CURRICULUM.items():
        for subject_name, hours in entries.items():
            session.add(
                CurriculumEntry(
                    grade_group_id=groups[group_name].id,
                    subject_id=subjects[subject_name].id,
                    weekly_hours=hours,
                )
            )

    for grade in range(1, 13):
        for section in SECTIONS:
            session.add(SchoolClass(grade=grade, section=section))

    teachers: list[Teacher] = []

    # CORE branches are kademe-locked: size per (subject, grade group).
    for group_name, entries in CURRICULUM.items():
        group = groups[group_name]
        classes_in_group = len(SECTIONS) * (group.max_grade - group.min_grade + 1)
        for subject_name, hours in entries.items():
            if SUBJECTS[subject_name] is not SubjectKind.CORE:
                continue
            for _ in range(teachers_needed(classes_in_group, hours)):
                teachers.append(
                    Teacher(
                        name=_teacher_name(len(teachers)),
                        subject_id=subjects[subject_name].id,
                        grade_group_id=group.id,
                        max_hours=MAX_HOURS,
                    )
                )

    # FREE branches span all kademes: size once over all 36 classes (2h each).
    total_classes = len(SECTIONS) * 12
    for subject_name, kind in SUBJECTS.items():
        if kind is not SubjectKind.FREE:
            continue
        for _ in range(teachers_needed(total_classes, 2)):
            teachers.append(
                Teacher(
                    name=_teacher_name(len(teachers)),
                    subject_id=subjects[subject_name].id,
                    grade_group_id=None,
                    max_hours=MAX_HOURS,
                )
            )

    session.add_all(teachers)
    session.commit()

    curriculum_count = sum(len(e) for e in CURRICULUM.values())
    print(
        f"Seeded: {len(groups)} grade groups, {len(subjects)} subjects, "
        f"{curriculum_count} curriculum entries, {len(SECTIONS) * 12} classes, "
        f"{len(teachers)} teachers."
    )


def main() -> None:
    with SessionLocal() as session:
        seed(session)


if __name__ == "__main__":
    main()
