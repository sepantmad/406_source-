"""Validate consistency between the public resource and curriculum indexes."""
import csv
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]


def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def validate(root=ROOT):
    resources = read_csv(root / "01-resources/resource-index.csv")
    coverage = read_csv(root / "03-topic-maps/curriculum-coverage.csv")
    chapters = read_csv(root / "03-topic-maps/official-chapter-index.csv")
    lessons = read_csv(root / "03-topic-maps/official-lesson-index.csv")
    errors = []

    resource_names = [row["filename"] for row in resources]
    coverage_names = [row["filename"] for row in coverage]
    if len(resource_names) != len(set(resource_names)):
        errors.append("resource index contains duplicate filenames")
    if len(coverage_names) != len(set(coverage_names)):
        errors.append("coverage index contains duplicate filenames")
    if set(resource_names) != set(coverage_names):
        errors.append("resource and coverage indexes do not contain the same PDF set")

    for rows, label, key_field in (
        (chapters, "chapter", "chapter_number"),
        (lessons, "lesson", "unit_number"),
    ):
        seen = set()
        for row in rows:
            key = (row["source_pdf"], row[key_field])
            if key in seen:
                errors.append(f"duplicate {label} index key: {key}")
            seen.add(key)
            if row["source_pdf"] not in set(resource_names):
                errors.append(f"{label} row references unknown PDF: {row['source_pdf']}")
            if not row.get("verification_status"):
                errors.append(f"{label} row lacks verification status: {key}")

    chapter_counts = {}
    lesson_counts = {}
    for row in chapters:
        chapter_counts[row["source_pdf"]] = chapter_counts.get(row["source_pdf"], 0) + 1
    for row in lessons:
        lesson_counts[row["source_pdf"]] = lesson_counts.get(row["source_pdf"], 0) + 1

    for row in coverage:
        filename = row["filename"]
        kind = row["index_type"]
        expected = int(row["indexed_records"])
        actual = chapter_counts.get(filename, 0) if kind == "chapter" else (
            lesson_counts.get(filename, 0) if kind == "lesson" else 0
        )
        if kind not in {"chapter", "lesson", "none"}:
            errors.append(f"unknown index_type for {filename}: {kind}")
        if expected != actual:
            errors.append(
                f"coverage count mismatch for {filename}: declared {expected}, actual {actual}"
            )

    return errors


def main():
    errors = validate()
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print("Curriculum index consistency check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
