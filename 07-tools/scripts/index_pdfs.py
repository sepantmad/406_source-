#!/usr/bin/env python3
"""Build a reviewable, source-grounded catalog of official textbook PDFs.

The script deliberately does not promote extracted text to verified chapter or
subtopic titles. It preserves the likely contents pages for human/visual review.
"""
from __future__ import annotations

import csv
import re
import unicodedata
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[2]
RESOURCE_DIR = ROOT / "01-resources"
TECHNICAL_OUT = RESOURCE_DIR / "pdf-technical-review.csv"
TOC_OUT = RESOURCE_DIR / "pdf-toc-candidates.csv"
COVERAGE_OUT = RESOURCE_DIR / "pdf-toc-coverage.csv"

MAX_SCAN_PAGES = 60
TOC_CONTEXT_AFTER = 7
FALLBACK_EARLY_PAGES = 20
MAX_PAGE_TEXT = 18000
TOC_MARKERS = ("فهرست", "فهرستمطالب", "الفهرس", "المحتويات", "contents", "tableofcontents")


def clean(value: str, limit: int | None = None) -> str:
    value = re.sub(r"\s+", " ", value or "").strip()
    return value if limit is None else value[:limit]


def normalize_toc_text(value: str) -> str:
    # Persian and Arabic contents pages use tatweel, combining marks,
    # zero-width characters, and multiple spellings of the contents heading.
    value = unicodedata.normalize("NFKC", value or "").lower()
    value = value.replace("\u0640", "")
    value = re.sub(r"[\u200b-\u200f\u202a-\u202e\ufeff]", "", value)
    value = "".join(
        char for char in value
        if unicodedata.category(char) not in {"Mn", "Me"}
    )
    return re.sub(r"[^a-z\u0600-\u06ff]+", "", value)


def has_toc_marker(value: str) -> bool:
    normalized = normalize_toc_text(value)
    return any(marker in normalized for marker in TOC_MARKERS)


def main() -> None:
    technical_rows: list[dict[str, object]] = []
    toc_rows: list[dict[str, object]] = []
    coverage_rows: list[dict[str, object]] = []

    for pdf in sorted(ROOT.glob("*.pdf")):
        try:
            reader = PdfReader(str(pdf), strict=False)
            metadata = reader.metadata or {}
            first_text = reader.pages[0].extract_text() if reader.pages else ""
            first_lines = [clean(x, 180) for x in (first_text or "").splitlines() if clean(x)]
            scan_count = min(len(reader.pages), MAX_SCAN_PAGES)
            page_texts: dict[int, str] = {}

            for page_number in range(1, scan_count + 1):
                try:
                    page_texts[page_number] = reader.pages[page_number - 1].extract_text() or ""
                except Exception:
                    page_texts[page_number] = ""

            toc_start = next(
                (number for number, value in page_texts.items() if has_toc_marker(value)),
                None,
            )

            if toc_start is not None:
                first_page = max(1, toc_start - 1)
                last_page = min(scan_count, toc_start + TOC_CONTEXT_AFTER)
                selected_pages = list(range(first_page, last_page + 1))
                selection_method = "toc_marker_plus_context"
            else:
                selected_pages = list(range(1, min(scan_count, FALLBACK_EARLY_PAGES) + 1))
                selection_method = "early_pages_fallback_no_toc_marker"

            nonempty_pages = 0
            for page_number in selected_pages:
                raw_text = page_texts.get(page_number, "")
                if raw_text.strip():
                    nonempty_pages += 1
                if toc_start is not None and page_number == toc_start:
                    page_role = "toc_start"
                elif toc_start is not None:
                    page_role = "toc_context_or_continuation"
                else:
                    page_role = "fallback_review_page"

                toc_rows.append({
                    "filename": pdf.name,
                    "source_page": page_number,
                    "toc_start_page": toc_start if toc_start is not None else "",
                    "selection_method": selection_method,
                    "page_role": page_role,
                    "extracted_text": clean(raw_text, MAX_PAGE_TEXT),
                    "review_status": "needs_visual_review",
                })

            extraction_status = "ok" if nonempty_pages else "no_extractable_text_in_review_window"
            technical_rows.append({
                "filename": pdf.name,
                "page_count": len(reader.pages),
                "pdf_metadata_title": clean(str(metadata.get("/Title", "")), 300),
                "cover_text_candidate": " | ".join(first_lines[:5])[:700],
                "toc_start_page_candidate": toc_start if toc_start is not None else "",
                "review_pages": ";".join(map(str, selected_pages)),
                "extraction_status": extraction_status,
            })
            coverage_rows.append({
                "filename": pdf.name,
                "page_count": len(reader.pages),
                "scan_window_pages": scan_count,
                "toc_start_page_candidate": toc_start if toc_start is not None else "",
                "selection_method": selection_method,
                "review_pages": ";".join(map(str, selected_pages)),
                "nonempty_review_pages": nonempty_pages,
                "coverage_status": (
                    "toc_marker_found_needs_visual_review"
                    if toc_start is not None
                    else "toc_marker_not_found_manual_review_required"
                ),
            })
        except Exception as exc:
            technical_rows.append({
                "filename": pdf.name,
                "page_count": "",
                "pdf_metadata_title": "",
                "cover_text_candidate": "",
                "toc_start_page_candidate": "",
                "review_pages": "",
                "extraction_status": f"error:{type(exc).__name__}",
            })
            coverage_rows.append({
                "filename": pdf.name,
                "page_count": "",
                "scan_window_pages": "",
                "toc_start_page_candidate": "",
                "selection_method": "error",
                "review_pages": "",
                "nonempty_review_pages": 0,
                "coverage_status": f"extraction_error:{type(exc).__name__}",
            })

    RESOURCE_DIR.mkdir(parents=True, exist_ok=True)
    with TECHNICAL_OUT.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=[
            "filename", "page_count", "pdf_metadata_title", "cover_text_candidate",
            "toc_start_page_candidate", "review_pages", "extraction_status"
        ])
        writer.writeheader()
        writer.writerows(technical_rows)

    with TOC_OUT.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=[
            "filename", "source_page", "toc_start_page", "selection_method",
            "page_role", "extracted_text", "review_status"
        ])
        writer.writeheader()
        writer.writerows(toc_rows)

    with COVERAGE_OUT.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=[
            "filename", "page_count", "scan_window_pages", "toc_start_page_candidate",
            "selection_method", "review_pages", "nonempty_review_pages", "coverage_status"
        ])
        writer.writeheader()
        writer.writerows(coverage_rows)

    print(
        f"Processed {len(technical_rows)} PDFs; "
        f"preserved {len(toc_rows)} review pages; "
        f"wrote {COVERAGE_OUT.name}."
    )


if __name__ == "__main__":
    main()
