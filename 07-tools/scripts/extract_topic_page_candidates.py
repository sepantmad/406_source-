"""Extract conservative PDF body-page candidates for curriculum topics.

Only title occurrences near the beginning of a page are retained. This is
discovery data, never proof of a chapter boundary; visual review is required.
"""
import csv
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "03-topic-maps/topic-catalog.csv"
OUTPUT = ROOT / "03-topic-maps/topic-page-candidates.csv"
MIN_BODY_PAGE = 9
HEADING_WINDOW = 420
MAX_TITLE_OFFSET = 350


def normalize(value):
    value = unicodedata.normalize("NFKC", value or "")
    value = value.replace("\u200c", "").replace("\u200f", "").replace("\u0640", "")
    value = "".join(ch for ch in value if unicodedata.category(ch) != "Mn")
    value = value.translate(str.maketrans({"ي": "ی", "ك": "ک", "ۀ": "ه", "ة": "ه"}))
    return re.sub(r"[\W_]+", "", value, flags=re.UNICODE).lower()


def read_catalog(path=CATALOG):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def locate_topics(pdf_path, topics, reader_factory=None):
    if reader_factory is None:
        from pypdf import PdfReader
        reader_factory = PdfReader
    reader = reader_factory(str(pdf_path))
    page_texts = []
    for page in reader.pages:
        try:
            page_texts.append(page.extract_text() or "")
        except Exception:
            page_texts.append("")
    results = []
    for topic in topics:
        title = normalize(topic.get("topic_title", ""))
        hits = []
        if title:
            for page_number, text in enumerate(page_texts, start=1):
                if page_number < MIN_BODY_PAGE:
                    continue
                # Chapter/lesson headings normally occur near the page top.
                # Ignore ordinary body mentions later in the extracted text.
                heading_text = normalize(text[:HEADING_WINDOW])
                offset = heading_text.find(title)
                if 0 <= offset <= MAX_TITLE_OFFSET:
                    hits.append((page_number, " ".join(text.split())[:360]))
        results.append({
            "topic_id": topic["topic_id"],
            "source_pdf": topic["source_pdf"],
            "topic_title": topic["topic_title"],
            "candidate_start_pdf_pages": ";".join(str(page) for page, _ in hits),
            "match_count": str(len(hits)),
            "evidence_excerpt": hits[0][1] if len(hits) == 1 else "",
            "verification_status": "needs_visual_review",
            "notes": (
                "No title occurrence near the beginning of a body page; inspect manually."
                if not hits else
                "Heading-position text candidate only; inspect the PDF page image before accepting."
            ),
        })
    return results, len(page_texts)


def build(root=ROOT, reader_factory=None):
    catalog_path = root / "03-topic-maps/topic-catalog.csv"
    with catalog_path.open("r", encoding="utf-8-sig", newline="") as handle:
        catalog = list(csv.DictReader(handle))
    by_pdf = {}
    for topic in catalog:
        by_pdf.setdefault(topic["source_pdf"], []).append(topic)
    output = []
    totals = {}
    for filename, topics in sorted(by_pdf.items()):
        pdf_path = root / filename
        if not pdf_path.is_file():
            raise FileNotFoundError(f"Source PDF not found: {filename}")
        rows, page_count = locate_topics(pdf_path, topics, reader_factory)
        output.extend(rows)
        totals[filename] = {"pages": page_count, "topics": len(rows),
                            "matched": sum(int(row["match_count"]) > 0 for row in rows)}
    return output, totals


def main():
    rows, totals = build()
    fields = ["topic_id", "source_pdf", "topic_title", "candidate_start_pdf_pages",
              "match_count", "evidence_excerpt", "verification_status", "notes"]
    with OUTPUT.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, quoting=csv.QUOTE_ALL, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    matched = sum(int(row["match_count"]) > 0 for row in rows)
    print(f"Generated {len(rows)} conservative page candidates; {matched} topics have at least one heading-position match.")
    print("All candidates remain needs_visual_review; no page range was verified.")
    for filename, summary in totals.items():
        print(f"{filename}: {summary['matched']}/{summary['topics']} topics matched; {summary['pages']} PDF pages.")


if __name__ == "__main__":
    main()
