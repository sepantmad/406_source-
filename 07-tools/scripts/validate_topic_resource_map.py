"""Validate the topic-to-resource map against its source indexes and review queue."""
import csv
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
VERIFIED = "visually_verified"


def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def validate(root=ROOT):
    mapping = read_csv(root / "03-topic-maps/topic-resource-map.csv")
    catalog = read_csv(root / "03-topic-maps/topic-catalog.csv")
    queue = read_csv(root / "03-topic-maps/visual-review-queue.csv")
    resources = read_csv(root / "01-resources/resource-index.csv")
    errors = []

    def index(rows, label):
        result = {}
        for row in rows:
            key = row.get("topic_id", "")
            if not key:
                errors.append(f"{label} row has no topic_id")
            elif key in result:
                errors.append(f"{label} contains duplicate topic_id: {key}")
            else:
                result[key] = row
        return result

    mapped = index(mapping, "topic-resource-map")
    topics = index(catalog, "topic-catalog")
    reviews = index(queue, "visual-review-queue")
    resource_names = {row.get("filename", "") for row in resources}

    if set(mapped) != set(topics):
        errors.append("topic-resource-map and topic-catalog topic_id sets differ")
    if set(mapped) != set(reviews):
        errors.append("topic-resource-map and visual-review-queue topic_id sets differ")

    for topic_id, row in mapped.items():
        topic = topics.get(topic_id)
        review = reviews.get(topic_id)
        pdf = row.get("source_pdf", "")
        if pdf not in resource_names:
            errors.append(f"{topic_id}: unknown source PDF {pdf}")
        if not row.get("source_pdf_page", "").isdigit() or int(row["source_pdf_page"]) < 1:
            errors.append(f"{topic_id}: invalid source_pdf_page")
        if row.get("resource_type") not in {"chapter", "lesson"}:
            errors.append(f"{topic_id}: invalid resource_type")
        if topic:
            expected_title = topic.get("topic_title", "")
            actual_title = row.get("chapter_title") or row.get("subtopic_title", "")
            if row.get("source_pdf") != topic.get("source_pdf"):
                errors.append(f"{topic_id}: source PDF differs from topic catalog")
            if row.get("source_pdf_page") != topic.get("source_pdf_page"):
                errors.append(f"{topic_id}: TOC PDF page differs from topic catalog")
            if actual_title != expected_title:
                errors.append(f"{topic_id}: title differs from topic catalog")
            expected_type = topic.get("topic_type", "")
            if row.get("resource_type") != expected_type:
                errors.append(f"{topic_id}: resource type differs from topic catalog")
        if review:
            if row.get("verification_status") != review.get("current_verification_status"):
                errors.append(f"{topic_id}: verification status differs from review queue")
            if review.get("review_result") != "verified":
                errors.append(f"{topic_id}: visual review is not complete")
            elif row.get("verification_status") != VERIFIED:
                errors.append(f"{topic_id}: verified review must have visually_verified status")

    return errors


def main():
    errors = validate()
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print("Topic-resource map consistency check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
