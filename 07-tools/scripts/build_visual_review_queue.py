"""Build a manual visual-review queue from the generated public topic catalog."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "03-topic-maps/topic-catalog.csv"
OUTPUT = ROOT / "03-topic-maps/visual-review-queue.csv"


def main():
    with SOURCE.open("r", encoding="utf-8-sig", newline="") as handle:
        topics = list(csv.DictReader(handle))
    fields = [
        "topic_id", "source_pdf", "source_pdf_page", "topic_title",
        "current_verification_status", "reviewed_by", "reviewed_at",
        "review_result", "correction_notes",
    ]
    rows = [{
        "topic_id": row["topic_id"],
        "source_pdf": row["source_pdf"],
        "source_pdf_page": row["source_pdf_page"],
        "topic_title": row["topic_title"],
        "current_verification_status": row["verification_status"],
        "reviewed_by": "",
        "reviewed_at": "",
        "review_result": "pending",
        "correction_notes": "",
    } for row in topics]
    with OUTPUT.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, quoting=csv.QUOTE_ALL, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Generated {len(rows)} visual-review tasks")


if __name__ == "__main__":
    main()
