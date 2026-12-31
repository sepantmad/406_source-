#!/usr/bin/env python3
"""Extract explicit prerequisite-related passages for human review.

This tool discovers evidence candidates only. It never creates prerequisite
edges or treats chapter order as evidence.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "03-topic-maps/prerequisite-evidence-candidates.csv"
PATTERNS = (
    ("explicit_prerequisite", re.compile(r"پیش\s*نیاز(?:های)?")),
    ("recall_reference", re.compile(r"یادآوری|به خاطر آورید|به یاد دارید")),
    ("prior_learning_reference", re.compile(r"آموخته\s*اید|قبلاً\s+خوانده")),
)
FIELDS = [
    "source_pdf", "pdf_page", "evidence_type", "matched_phrase",
    "context", "review_status", "review_notes",
]


def normalize(value: str) -> str:
    value = (value or "").replace("\u200c", " ").replace("\u0640", "")
    return re.sub(r"\s+", " ", value).strip()


def find_evidence(text: str):
    """Return unique matching phrases with short surrounding context."""
    value = normalize(text)
    found = []
    seen = set()
    for evidence_type, pattern in PATTERNS:
        for match in pattern.finditer(value):
            start = max(0, match.start() - 180)
            end = min(len(value), match.end() + 220)
            context = value[start:end].strip()
            key = (evidence_type, match.group(0), context)
            if key not in seen:
                seen.add(key)
                found.append({
                    "evidence_type": evidence_type,
                    "matched_phrase": match.group(0),
                    "context": context,
                })
    return found


def scan_pdf(path: Path):
    """Read one PDF; import the optional parser only for the scanning command."""
    from pypdf import PdfReader

    rows = []
    reader = PdfReader(str(path), strict=False)
    for page_number, page in enumerate(reader.pages, start=1):
        try:
            text = page.extract_text() or ""
        except Exception:
            continue
        for item in find_evidence(text):
            rows.append({
                "source_pdf": path.name,
                "pdf_page": page_number,
                **item,
                "review_status": "needs_review",
                "review_notes": "",
            })
    return rows


def main():
    rows = []
    for pdf in sorted(ROOT.glob("*.pdf")):
        try:
            rows.extend(scan_pdf(pdf))
        except Exception as exc:
            print(f"Skipped {pdf.name}: {type(exc).__name__}")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=FIELDS, quoting=csv.QUOTE_ALL, lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(rows)
    print(f"Found {len(rows)} prerequisite-related evidence candidates; all require review.")


if __name__ == "__main__":
    main()
