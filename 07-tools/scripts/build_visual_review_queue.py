"""Build a deterministic visual-review queue while preserving completed reviews."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "03-topic-maps/topic-catalog.csv"
OUTPUT = ROOT / "03-topic-maps/visual-review-queue.csv"

FIELDS = [
    "topic_id", "source_pdf", "source_pdf_page", "topic_title",
    "current_verification_status", "reviewed_by", "reviewed_at",
    "review_result", "correction_notes",
]


def read_rows(path):
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def build(topics, previous_reviews=()):
    """Preserve review decisions for stable IDs; new topics start pending."""
    previous = {row["topic_id"]: row for row in previous_reviews if row.get("topic_id")}
    rows = []
    seen = set()
    for topic in topics:
        topic_id = topic["topic_id"]
        if not topic_id:
            raise ValueError("topic_id must not be empty")
        if topic_id in seen:
            raise ValueError(f"duplicate topic_id: {topic_id}")
        seen.add(topic_id)
        old = previous.get(topic_id, {})
        rows.append({
            "topic_id": topic_id,
            "source_pdf": topic["source_pdf"],
            "source_pdf_page": topic.get("source_pdf_page", ""),
            "topic_title": topic["topic_title"],
            "current_verification_status": topic["verification_status"],
            "reviewed_by": old.get("reviewed_by", ""),
            "reviewed_at": old.get("reviewed_at", ""),
            "review_result": old.get("review_result", "pending"),
            "correction_notes": old.get("correction_notes", ""),
        })
    return rows


def main():
    topics = read_rows(SOURCE)
    previous = read_rows(OUTPUT)
    rows = build(topics, previous)
    with OUTPUT.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, quoting=csv.QUOTE_ALL, lineterminator="\\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Generated {len(rows)} visual-review tasks; preserved prior decisions for matching IDs.")


if __name__ == "__main__":
    main()
