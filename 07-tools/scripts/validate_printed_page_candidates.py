"""Validate printed-page anchor candidates; never promote them to verified pages."""
from __future__ import annotations

import csv
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
QUEUE = ROOT / "03-topic-maps/printed-page-anchor-candidates.csv"
FIELDS = [
    "topic_id", "source_pdf", "topic_title", "printed_start_page",
    "candidate_pdf_pages", "match_count", "verification_status", "notes",
]


def validate_rows(rows, known_topics, known_pdfs):
    errors = []
    seen = set()
    for line, row in enumerate(rows, start=2):
        topic_id = row.get("topic_id", "").strip()
        if not topic_id:
            errors.append(f"line {line}: topic_id is required")
            continue
        if topic_id in seen:
            errors.append(f"line {line}: duplicate topic_id {topic_id}")
        seen.add(topic_id)
        if topic_id not in known_topics:
            errors.append(f"line {line}: unknown topic_id {topic_id}")
        if row.get("source_pdf", "").strip() not in known_pdfs:
            errors.append(f"line {line}: unknown source PDF")
        try:
            printed = int(row.get("printed_start_page", "").strip())
            if printed < 1:
                raise ValueError
        except ValueError:
            errors.append(f"line {line}: printed_start_page must be positive")
        raw = row.get("candidate_pdf_pages", "").strip()
        pages = []
        if raw:
            try:
                pages = [int(value) for value in raw.split(";")]
                if any(value < 1 for value in pages):
                    raise ValueError
            except ValueError:
                errors.append(f"line {line}: candidate PDF pages must be positive integers")
                pages = []
            if pages != sorted(set(pages)):
                errors.append(f"line {line}: candidate PDF pages must be unique and ascending")
        try:
            count = int(row.get("match_count", "").strip())
            if count < 0 or count != len(pages):
                raise ValueError
        except ValueError:
            errors.append(f"line {line}: match_count must equal candidate page count")
        if row.get("verification_status", "").strip() != "needs_visual_review":
            errors.append(f"line {line}: anchors must remain needs_visual_review")
        if not row.get("notes", "").strip():
            errors.append(f"line {line}: notes are required")
    return errors


def validate(root=ROOT):
    queue = root / "03-topic-maps/printed-page-anchor-candidates.csv"
    if not queue.exists():
        return []
    with (root / "03-topic-maps/topic-catalog.csv").open("r", encoding="utf-8-sig", newline="") as handle:
        topics = {row["topic_id"] for row in csv.DictReader(handle)}
    with queue.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != FIELDS:
            raise ValueError("printed page anchor CSV columns do not match specification")
        rows = list(reader)
    known_pdfs = {path.name for path in root.glob("*.pdf")}
    return validate_rows(rows, topics, known_pdfs)


def main():
    try:
        errors = validate()
    except (OSError, ValueError, csv.Error) as exc:
        print(f"printed page anchor validation: {exc}", file=sys.stderr)
        return 1
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    if not QUEUE.exists():
        print("Printed-page anchor queue not generated yet; validation skipped.")
    else:
        print("Printed-page anchor queue validation passed; all rows remain unverified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
