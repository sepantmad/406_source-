#!/usr/bin/env python3
"""Extract minimal, non-personal catalog metadata from repository PDFs."""
# Generated index output contains metadata only, never personal study records.
from __future__ import annotations

import csv
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "01-resources" / "pdf-technical-review.csv"
TOC_MARKERS = ("فهرست", "فهرست مطالب", "contents", "table of contents")


def clean(value: str, limit: int = 180) -> str:
    value = re.sub(r"\s+", " ", value or "").strip()
    return value[:limit]


def main() -> None:
    rows = []
    for pdf in sorted(ROOT.glob("*.pdf")):
        try:
            reader = PdfReader(str(pdf), strict=False)
            metadata = reader.metadata or {}
            first_text = reader.pages[0].extract_text() if reader.pages else ""
            first_lines = [clean(x) for x in (first_text or "").splitlines() if clean(x)]
            toc_pages = []
            for number, page in enumerate(reader.pages[:35], start=1):
                page_text = (page.extract_text() or "").lower()
                if any(marker in page_text for marker in TOC_MARKERS):
                    toc_pages.append(str(number))
            rows.append({
                "filename": pdf.name,
                "page_count": len(reader.pages),
                "pdf_metadata_title": clean(str(metadata.get("/Title", ""))),
                "cover_text_candidate": " | ".join(first_lines[:5])[:500],
                "toc_page_candidates": ";".join(toc_pages),
                "extraction_status": "ok",
            })
        except Exception as exc:
            rows.append({
                "filename": pdf.name,
                "page_count": "",
                "pdf_metadata_title": "",
                "cover_text_candidate": "",
                "toc_page_candidates": "",
                "extraction_status": f"error:{type(exc).__name__}",
            })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=[
            "filename", "page_count", "pdf_metadata_title",
            "cover_text_candidate", "toc_page_candidates", "extraction_status"
        ])
        writer.writeheader()
        writer.writerows(rows)
    print(f"Processed {len(rows)} PDFs; wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
