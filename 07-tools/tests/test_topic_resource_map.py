import csv
import tempfile
import unittest
from pathlib import Path

from scripts.validate_topic_resource_map import validate


def write_csv(path, headers, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


class TopicResourceMapTests(unittest.TestCase):
    def fixture(self, root):
        write_csv(root / "03-topic-maps/topic-resource-map.csv",
                  ["topic_id", "source_pdf", "chapter_title", "subtopic_title",
                   "source_pdf_page", "resource_type", "verification_status"],
                  [{"topic_id": "B-CH01", "source_pdf": "book.pdf",
                    "chapter_title": "Chapter One", "subtopic_title": "",
                    "source_pdf_page": "5", "resource_type": "chapter",
                    "verification_status": "visually_verified"}])
        write_csv(root / "03-topic-maps/topic-catalog.csv",
                  ["topic_id", "source_pdf", "topic_title", "source_pdf_page", "topic_type"],
                  [{"topic_id": "B-CH01", "source_pdf": "book.pdf",
                    "topic_title": "Chapter One", "source_pdf_page": "5",
                    "topic_type": "chapter"}])
        write_csv(root / "03-topic-maps/visual-review-queue.csv",
                  ["topic_id", "current_verification_status", "review_result"],
                  [{"topic_id": "B-CH01", "current_verification_status": "visually_verified",
                    "review_result": "verified"}])
        write_csv(root / "01-resources/resource-index.csv",
                  ["filename"], [{"filename": "book.pdf"}])

    def test_consistent_map_passes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.fixture(root)
            self.assertEqual(validate(root), [])

    def test_status_drift_is_reported(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.fixture(root)
            write_csv(root / "03-topic-maps/topic-resource-map.csv",
                      ["topic_id", "source_pdf", "chapter_title", "subtopic_title",
                       "source_pdf_page", "resource_type", "verification_status"],
                      [{"topic_id": "B-CH01", "source_pdf": "book.pdf",
                        "chapter_title": "Chapter One", "subtopic_title": "",
                        "source_pdf_page": "5", "resource_type": "chapter",
                        "verification_status": "needs_review"}])
            self.assertTrue(any("verification status differs" in e for e in validate(root)))

    def test_unknown_pdf_is_reported(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.fixture(root)
            write_csv(root / "03-topic-maps/topic-resource-map.csv",
                      ["topic_id", "source_pdf", "chapter_title", "subtopic_title",
                       "source_pdf_page", "resource_type", "verification_status"],
                      [{"topic_id": "B-CH01", "source_pdf": "missing.pdf",
                        "chapter_title": "Chapter One", "subtopic_title": "",
                        "source_pdf_page": "5", "resource_type": "chapter",
                        "verification_status": "visually_verified"}])
            self.assertTrue(any("unknown source PDF" in e for e in validate(root)))


if __name__ == "__main__":
    unittest.main()
