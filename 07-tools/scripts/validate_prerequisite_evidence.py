"""Validate the generated prerequisite-evidence review queue."""
from __future__ import annotations

import csv
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
QUEUE = ROOT / "03-topic-maps/prerequisite-evidence-candidates.csv"
FIELDS = [
    "source_pdf", "pdf_page", "evidence_type", "matched_phrase",
    "context", "review_status", "review_notes",
]
ALLOWED_TYPES = {"explicit_prerequisite", "recall_reference", "prior_learning_reference"}


def validate_rows(rows, known_pdfs):
    errors = []
    seen = set()
    for line, row in enumerate(rows, start=2):
        source = row.get("source_pdf", "").strip()
        page = row.get("pdf_page", "").strip()
        kind = row.get("evidence_type", "").strip()
        phrase = row.get("matched_phrase", "").strip()
        context = row.get("context", "").strip()
        status = row.get("review_status", "").strip()
        if source not in known_pdfs:
            errors.append(f"line {line}: unknown source PDF {source!r}")
        try:
            if int(page) < 1:
                raise ValueError
        except (TypeError, ValueError):
            errors.append(f"line {line}: pdf_page must be a positive integer")
        if kind not in ALLOWED_TYPES:
            errors.append(f"line {line}: unsupported evidence_type {kind!r}")
        if not phrase or not context:
            errors.append(f"line {line}: matched phrase and context are required")
        if status != "needs_review":
            errors.append(f"line {line}: candidates must remain needs_review until manually reviewed")
        key = (source, page, kind, phrase, context)
        if key in seen:
            errors.append(f"line {line}: duplicate evidence candidate")
        seen.add(key)
    return errors


def validate(queue_path=QUEUE, resource_root=ROOT):
    # The PDF indexing workflow generates this artifact asynchronously. A fresh
    # checkout may legitimately precede that workflow, so absence is not failure.
    if not queue_path.exists():
        return []
    with queue_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != FIELDS:
            raise ValueError("prerequisite evidence CSV columns do not match the specification")
        rows = list(reader)
    known_pdfs = {path.name for path in resource_root.glob("*.pdf")}
    return validate_rows(rows, known_pdfs)


def main():
    try:
        errors = validate()
    except (OSError, ValueError, csv.Error) as exc:
        print(f"prerequisite evidence validation: {exc}", file=sys.stderr)
        return 1
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    if not QUEUE.exists():
        print("Prerequisite evidence queue not generated yet; validation skipped.")
        return 0
    print("Prerequisite evidence review queue validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
