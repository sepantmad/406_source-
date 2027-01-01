"""Find PDF pages whose isolated footer/header number matches a verified printed start page.

These are candidates only. A printed page number match is not proof of a chapter
boundary; every result remains queued for visual review.
"""
from __future__ import annotations

import csv
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "03-topic-maps/topic-catalog.csv"
CHAPTERS = ROOT / "03-topic-maps/official-chapter-index.csv"
LESSONS = ROOT / "03-topic-maps/official-lesson-index.csv"
OUTPUT = ROOT / "03-topic-maps/printed-page-anchor-candidates.csv"
FIELDS = [
    "topic_id", "source_pdf", "topic_title", "printed_start_page",
    "candidate_pdf_pages", "match_count", "verification_status", "notes",
]


def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def normalize_digits(value):
    value = unicodedata.normalize("NFKC", value or "")
    return value.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789"))


def extract_printed_start(note):
    match = re.search(r"صفحه\s*آغاز\s*چاپی\s*(?:فصل|درس)\s*[:：]\s*(\d+)", note or "")
    return int(match.group(1)) if match else None


def build_printed_page_map(chapter_rows, lesson_rows):
    result = {}
    for row in chapter_rows:
        number = extract_printed_start(row.get("notes", ""))
        if number is not None:
            key = (row.get("source_pdf", ""), "chapter", row.get("chapter_number", ""))
            result[key] = number
    # Some lesson indexes store the printed start page directly in
    # source_pdf_page. Use that fallback only when values are unique within
    # the PDF; repeated values usually indicate that the column contains a
    # shared TOC page instead of printed lesson starts.
    grouped = {}
    for row in lesson_rows:
        number = extract_printed_start(row.get("notes", ""))
        key = (row.get("source_pdf", ""), "lesson", row.get("unit_number", ""))
        if number is not None:
            result[key] = number
        else:
            grouped.setdefault(row.get("source_pdf", ""), []).append(row)
    for filename, rows in grouped.items():
        values = [row.get("source_pdf_page", "").strip() for row in rows]
        if values and all(value.isdigit() for value in values) and len(set(values)) == len(values):
            for row in rows:
                key = (filename, "lesson", row.get("unit_number", ""))
                result[key] = int(row["source_pdf_page"])
    return result


def page_has_isolated_number(page_text, target):
    target_text = str(target)
    for line in normalize_digits(page_text).splitlines():
        if line.strip() == target_text:
            return True
    return False


def locate_page_anchors(pdf_path, target, reader_factory=None):
    if reader_factory is None:
        from pypdf import PdfReader
        reader_factory = PdfReader
    reader = reader_factory(str(pdf_path))
    matches = []
    for page_number, page in enumerate(reader.pages, start=1):
        try:
            page_text = page.extract_text() or ""
        except Exception:
            page_text = ""
        if page_has_isolated_number(page_text, target):
            matches.append(page_number)
    return matches


def build(root=ROOT, reader_factory=None):
    catalog = read_csv(root / "03-topic-maps/topic-catalog.csv")
    chapters = read_csv(root / "03-topic-maps/official-chapter-index.csv")
    lessons = read_csv(root / "03-topic-maps/official-lesson-index.csv")
    printed_pages = build_printed_page_map(chapters, lessons)
    by_pdf = {}
    for topic in catalog:
        topic_type = topic.get("topic_type", "")
        number = topic.get("topic_number", "")
        key = (topic.get("source_pdf", ""), topic_type, number)
        target = printed_pages.get(key)
        if target is not None:
            by_pdf.setdefault(topic["source_pdf"], []).append((topic, target))

    rows = []
    for filename, topics in sorted(by_pdf.items()):
        pdf_path = root / filename
        if not pdf_path.is_file():
            raise FileNotFoundError(f"Source PDF not found: {filename}")
        for topic, target in topics:
            pages = locate_page_anchors(pdf_path, target, reader_factory)
            rows.append({
                "topic_id": topic["topic_id"],
                "source_pdf": filename,
                "topic_title": topic["topic_title"],
                "printed_start_page": str(target),
                "candidate_pdf_pages": ";".join(map(str, pages)),
                "match_count": str(len(pages)),
                "verification_status": "needs_visual_review",
                "notes": (
                    "No isolated matching printed page number was extracted; inspect page images manually."
                    if not pages else
                    "Isolated printed-page-number match only; confirm chapter heading and page image manually."
                ),
            })
    return rows


def main():
    rows = build()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, quoting=csv.QUOTE_ALL, lineterminator="\\n")
        writer.writeheader()
        writer.writerows(rows)
    matched = sum(int(row["match_count"]) > 0 for row in rows)
    print(f"Generated {len(rows)} printed-page anchor candidates; {matched} have at least one isolated page-number match.")
    print("All rows remain needs_visual_review; no page was verified.")


if __name__ == "__main__":
    main()
