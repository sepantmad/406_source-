"""Build a deterministic, non-personal topic catalog from verified index inputs."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHAPTERS = ROOT / "03-topic-maps/official-chapter-index.csv"
LESSONS = ROOT / "03-topic-maps/official-lesson-index.csv"
OUTPUT = ROOT / "03-topic-maps/topic-catalog.csv"


def load(path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def build(chapters, lessons):
    rows = []
    for source, records, number_field, title_field, kind in (
        ("chapter", chapters, "chapter_number", "chapter_title", "chapter"),
        ("lesson", lessons, "unit_number", "unit_title", "lesson"),
    ):
        for record in records:
            filename = record["source_pdf"]
            number = int(record[number_field])
            topic_id = f"{filename.rsplit('.', 1)[0]}-{kind[:2].upper()}{number:02d}"
            rows.append({
                "topic_id": topic_id,
                "source_pdf": filename,
                "grade": record["grade"],
                "subject": record["subject"],
                "topic_type": kind,
                "topic_number": str(number),
                "topic_title": record[title_field],
                "source_pdf_page": record.get("source_pdf_page", ""),
                "verification_status": record["verification_status"],
                "prerequisites_status": "not_defined_pending_curriculum_review",
            })
    rows.sort(key=lambda row: (row["source_pdf"], row["topic_type"], int(row["topic_number"])))
    ids = [row["topic_id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("generated topic identifiers are not unique")
    return rows


def main():
    rows = build(load(CHAPTERS), load(LESSONS))
    fields = [
        "topic_id", "source_pdf", "grade", "subject", "topic_type",
        "topic_number", "topic_title", "source_pdf_page",
        "verification_status", "prerequisites_status",
    ]
    with OUTPUT.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, quoting=csv.QUOTE_ALL, lineterminator="\\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Generated {len(rows)} topic records at {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
