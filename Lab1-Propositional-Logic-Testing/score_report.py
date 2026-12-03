"""Lab 1 - Student Score Report.

Reads a CSV file with "name,score" rows, validates the data, sorts students by
score (highest first), and prints a report. The C++ version in
cpp/score_report.cpp must produce exactly the same output.

Run:
    python python/score_report.py data/scores.csv
"""

from __future__ import annotations

import argparse
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import TextIO

PASS_SCORE = 50.0
GRADE_CUTOFFS = (
    (80.0, "A"),
    (70.0, "B"),
    (60.0, "C"),
    (50.0, "D"),
)


@dataclass(frozen=True)
class Student:
    """A validated student record."""

    name: str
    score: float

    @property
    def grade(self) -> str:
        return grade_for(self.score)


def grade_for(score: float) -> str:
    """Return the letter grade for a score from 0 to 100."""
    for cutoff, grade in GRADE_CUTOFFS:
        if score >= cutoff:
            return grade
    return "F"


def parse_student(line: str) -> Student | None:
    """Parse one CSV line.

    Returns None for blank lines, comments, and the header. Raises ValueError
    with a user-facing reason when the line contains invalid data.
    """
    stripped = line.strip()
    if not stripped or stripped.startswith("#"):
        return None

    if stripped.count(",") != 1:
        raise ValueError("expected two columns: name,score")

    name_text, score_text = stripped.split(",", 1)
    name = name_text.strip()
    score_text = score_text.strip()

    if name.lower() == "name" and score_text.lower() == "score":
        return None

    if not name:
        raise ValueError("name is empty")

    try:
        score = float(score_text)
    except ValueError:
        raise ValueError(f"'{score_text}' is not a number") from None

    if not math.isfinite(score) or not 0.0 <= score <= 100.0:
        raise ValueError("score must be between 0 and 100")

    return Student(name, score)


def load_students(path: Path, warning_stream: TextIO) -> list[Student]:
    """Load and sort students, writing a warning for each invalid line.

    Raises OSError when the file cannot be opened.
    """
    students: list[Student] = []

    with path.open("r", encoding="utf-8-sig") as file:
        for line_number, line in enumerate(file, start=1):
            try:
                student = parse_student(line)
            except ValueError as error:
                print(
                    f"Line {line_number}: {error} (skipped)",
                    file=warning_stream,
                )
                continue

            if student is not None:
                students.append(student)

    # Python's sort is stable, like std::stable_sort in the C++ version.
    students.sort(key=lambda student: student.score, reverse=True)
    return students


def format_report(students: list[Student]) -> str:
    """Return the complete report as text, including a final newline."""
    if not students:
        raise ValueError("cannot format a report without students")

    total = sum(student.score for student in students)
    average = total / len(students)
    passed = sum(1 for student in students if student.score >= PASS_SCORE)
    pass_rate = passed / len(students) * 100.0

    lines = [
        "Score Report",
        "============",
    ]

    for index, student in enumerate(students, start=1):
        lines.append(f"{index}. {student.name}: {student.score:.2f} ({student.grade})")

    lines.extend(
        [
            "",
            f"Students : {len(students)}",
            f"Average  : {average:.2f}",
            f"Highest  : {students[0].score:.2f} ({students[0].name})",
            f"Lowest   : {students[-1].score:.2f} ({students[-1].name})",
            f"Passed   : {passed}/{len(students)} ({pass_rate:.2f}%)",
        ]
    )

    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Create a student score report from a CSV file.")
    parser.add_argument(
        "csv_file",
        nargs="?",
        default="data/scores.csv",
        help="CSV file with name,score rows (default: data/scores.csv)",
    )
    args = parser.parse_args(argv)

    try:
        students = load_students(Path(args.csv_file), sys.stderr)
    except OSError:
        print(f"Error: cannot open file '{args.csv_file}'", file=sys.stderr)
        return 1

    if not students:
        print("No valid scores found.", file=sys.stderr)
        return 1

    sys.stdout.write(format_report(students))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
