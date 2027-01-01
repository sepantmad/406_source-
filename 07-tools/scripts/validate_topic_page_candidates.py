"""Validate generated topic body-page candidates without promoting them to verified pages."""
from __future__ import annotations

import csv
import re
import unicodedata
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
QUEUE = ROOT / "03-topic-maps/topic-page-candidates.csv"
CATALOG = ROOT / "03-topic-maps/topic-catalog.csv"
FIELDS = [
    "topic_id", "source_pdf", "topic_title", "candidate_start_pdf_pages",
    "match_count", "evidence_excerpt", "verification_status", "notes",
]


def normalize_title(value):
    """Match the extractor's Persian/Arabic Unicode normalization."""
    value = unicodedata.normalize("NFKC", value or "")
    value = value.replace("\u200c", "").replace("\u200f", "").replace("\u0640", "")
    value = "".join(ch for ch in value if unicodedata.category(ch) != "Mn")
    value = value.translate(str.maketrans({"ي": "ی", "ك": "ک", "ۀ": "ه", "ة": "ه"}))
    return re.sub(r"[\\W_]+", "", value, flags=re.UNICODE).lower()


def validate_rows(rows, catalog_rows, known_pdfs):
    errors = []
    expected = {row["topic_id"]: row for row in catalog_rows}
    seen = set()
    for line, row in enumerate(rows, start=2):
        topic_id = row.get("topic_id", "").strip()
        if not topic_id:
            errors.append(f"line {line}: topic_id is required")
            continue
        if topic_id in seen:
            errors.append(f"line {line}: duplicate topic_id {topic_id!r}")
        seen.add(topic_id)
        topic = expected.get(topic_id)
        if topic is None:
            errors.append(f"line {line}: unknown topic_id {topic_id!r}")
        source = row.get("source_pdf", "").strip()
        if source not in known_pdfs:
            errors.append(f"line {line}: unknown source PDF {source!r}")
        if topic and source != topic.get("source_pdf", "").strip():
            errors.append(f"line {line}: source PDF does not match catalog for {topic_id}")
        if topic and normalize_title(row.get("topic_title")) != normalize_title(topic.get("topic_title")):
            errors.append(f"line {line}: title does not match catalog for {topic_id}")
        raw_pages = row.get("candidate_start_pdf_pages", "").strip()
        pages = []
        if raw_pages:
            try:
                pages = [int(value) for value in raw_pages.split(";")]
                if any(page < 1 for page in pages):
                    raise ValueError
            except ValueError:
                errors.append(f"line {line}: candidate pages must be positive integers")
                pages = []
            if pages != sorted(set(pages)):
                errors.append(f"line {line}: candidate pages must be unique and ascending")
        try:
            count = int(row.get("match_count", "").strip())
            if count < 0:
                raise ValueError
            if count != len(pages):
                errors.append(f"line {line}: match_count does not equal candidate page count")
        except ValueError:
            errors.append(f"line {line}: match_count must be a non-negative integer")
        if row.get("verification_status", "").strip() != "needs_visual_review":
            errors.append(f"line {line}: candidates must remain needs_visual_review")
        if not row.get("notes", "").strip():
            errors.append(f"line {line}: notes are required")
    missing = sorted(set(expected) - seen)
    for topic_id in missing:
        errors.append(f"missing candidate row for catalog topic {topic_id}")
    return errors


def validate(queue_path=QUEUE, catalog_path=CATALOG, resource_root=ROOT):
    if not queue_path.exists():
        return []
    with catalog_path.open("r", encoding="utf-8-sig", newline="") as handle:
        catalog = list(csv.DictReader(handle))
    with queue_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != FIELDS:
            raise ValueError("topic page candidates CSV columns do not match the specification")
        rows = list(reader)
    known_pdfs = {path.name for path in resource_root.glob("*.pdf")}
    return validate_rows(rows, catalog, known_pdfs)


def main():
    try:
        errors = validate()
    except (OSError, ValueError, csv.Error) as exc:
        print(f"topic page candidate validation: {exc}", file=sys.stderr)
        return 1
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    if not QUEUE.exists():
        print("Topic page candidate queue not generated yet; validation skipped.")
        return 0
    print("Topic page candidate queue validation passed; all rows remain unverified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
