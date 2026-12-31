"""Build a deterministic manual visual-review queue from the public topic catalog."""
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


def build(topics):
    """Return one pending review task per topic, without inventing review data."""
    rows = []
    seen = set()
    for topic in topics:
        topic_id = topic["topic_id"]
        if not topic_id:
            raise ValueError("topic_id must not be empty")
        if topic_id in seen:
            raise ValueError(f"duplicate topic_id: {topic_id}")
        seen.add(topic_id)
        rows.append({
            "topic_id": topic_id,
            "source_pdf": topic["source_pdf"],
            "source_pdf_page": topic.get("source_pdf_page", ""),
            "topic_title": topic["topic_title"],
            "current_verification_status": topic["verification_status"],
            "reviewed_by": "",
            "reviewed_at": "",
            "review_result": "pending",
            "correction_notes": "",
        })
    return rows


def main():
    with SOURCE.open("r", encoding="utf-8-sig", newline="") as handle:
        topics = list(csv.DictReader(handle))
    rows = build(topics)
    with OUTPUT.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, quoting=csv.QUOTE_ALL, lineterminator="\\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Generated {len(rows)} visual-review tasks")


if __name__ == "__main__":
    main()
