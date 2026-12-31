#!/usr/bin/env python3
"""Extract public, non-personal PDF metadata and table-of-contents candidates."""
from __future__ import annotations

import csv
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[2]
TECHNICAL_OUT = ROOT / "01-resources" / "pdf-technical-review.csv"
TOC_OUT = ROOT / "01-resources" / "pdf-toc-candidates.csv"
TOC_MARKERS = ("فهرست", "فهرست مطالب", "contents", "table of contents")
STRUCTURE_MARKERS = ("فصل", "درس", "بخش", "گفتار", "واحد", "chapter", "lesson", "section")
MAX_SCAN_PAGES = 35
MAX_PAGE_TEXT = 4500


def clean(value: str, limit: int = 180) -> str:
    value = re.sub(r"\s+", " ", value or "").strip()
    return value[:limit]


def page_candidate(text: str, page_number: int) -> tuple[bool, str]:
    normalized = (text or "").lower()
    reasons = []
    if any(marker in normalized for marker in TOC_MARKERS):
        reasons.append("toc_marker")
    if any(marker in normalized for marker in STRUCTURE_MARKERS):
        reasons.append("structure_marker")
    # Early pages are retained as review candidates even when extraction
    # cannot recognize Persian headings reliably.
    if page_number <= 12:
        reasons.append("early_page_review")
    return bool(reasons), ";".join(reasons)


def main() -> None:
    technical_rows = []
    toc_rows = []

    for pdf in sorted(ROOT.glob("*.pdf")):
        try:
            reader = PdfReader(str(pdf), strict=False)
            metadata = reader.metadata or {}
            first_text = reader.pages[0].extract_text() if reader.pages else ""
            first_lines = [clean(x) for x in (first_text or "").splitlines() if clean(x)]
            toc_pages = []

            for number, page in enumerate(reader.pages[:MAX_SCAN_PAGES], start=1):
                raw_text = page.extract_text() or ""
                if not raw_text.strip():
                    continue
                is_candidate, reason = page_candidate(raw_text, number)
                if is_candidate:
                    toc_pages.append(str(number))
                    toc_rows.append({
                        "filename": pdf.name,
                        "source_page": number,
                        "candidate_reason": reason,
                        "extracted_text": clean(raw_text, MAX_PAGE_TEXT),
                        "review_status": "needs_visual_or_text_review",
                    })

            technical_rows.append({
                "filename": pdf.name,
                "page_count": len(reader.pages),
                "pdf_metadata_title": clean(str(metadata.get("/Title", ""))),
                "cover_text_candidate": " | ".join(first_lines[:5])[:500],
                "toc_page_candidates": ";".join(toc_pages),
                "extraction_status": "ok",
            })
        except Exception as exc:
            technical_rows.append({
                "filename": pdf.name,
                "page_count": "",
                "pdf_metadata_title": "",
                "cover_text_candidate": "",
                "toc_page_candidates": "",
                "extraction_status": f"error:{type(exc).__name__}",
            })

    TECHNICAL_OUT.parent.mkdir(parents=True, exist_ok=True)
    with TECHNICAL_OUT.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=[
            "filename", "page_count", "pdf_metadata_title",
            "cover_text_candidate", "toc_page_candidates", "extraction_status"
        ])
        writer.writeheader()
        writer.writerows(technical_rows)

    with TOC_OUT.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=[
            "filename", "source_page", "candidate_reason",
            "extracted_text", "review_status"
        ])
        writer.writeheader()
        writer.writerows(toc_rows)

    print(
        f"Processed {len(technical_rows)} PDFs; "
        f"wrote {len(toc_rows)} TOC candidate pages to "
        f"{TOC_OUT.relative_to(ROOT)}"
    )


if __name__ == "__main__":
    main()
