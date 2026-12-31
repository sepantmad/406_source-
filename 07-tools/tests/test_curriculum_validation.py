import csv
import tempfile
import unittest
from pathlib import Path

from scripts.validate_curriculum_index import validate
from scripts.build_visual_review_queue import build as build_review_queue


def write_csv(path, headers, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


class CurriculumValidationTests(unittest.TestCase):
    def make_fixture(self, root):
        write_csv(root / "01-resources/resource-index.csv",
                  ["filename"], [{"filename": "book.pdf"}])
        write_csv(root / "03-topic-maps/curriculum-coverage.csv",
                  ["filename", "index_type", "indexed_records"],
                  [{"filename": "book.pdf", "index_type": "chapter", "indexed_records": "1"}])
        write_csv(root / "03-topic-maps/official-chapter-index.csv",
                  ["source_pdf", "chapter_number", "verification_status"],
                  [{"source_pdf": "book.pdf", "chapter_number": "1",
                    "verification_status": "needs_review"}])
        write_csv(root / "03-topic-maps/official-lesson-index.csv",
                  ["source_pdf", "unit_number", "verification_status"], [])

    def test_consistent_indexes_pass(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_fixture(root)
            self.assertEqual(validate(root), [])

    def test_coverage_count_mismatch_is_reported(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_fixture(root)
            write_csv(root / "03-topic-maps/curriculum-coverage.csv",
                      ["filename", "index_type", "indexed_records"],
                      [{"filename": "book.pdf", "index_type": "chapter", "indexed_records": "2"}])
            self.assertTrue(any("count mismatch" in e for e in validate(root)))

    def test_review_queue_is_pending_and_preserves_source_status(self):
        rows = build_review_queue([{
            "topic_id": "book-CH01", "source_pdf": "book.pdf",
            "source_pdf_page": "5", "topic_title": "فصل اول",
            "verification_status": "needs_visual_review",
        }])
        self.assertEqual(rows[0]["review_result"], "pending")
        self.assertEqual(rows[0]["reviewed_by"], "")
        self.assertEqual(rows[0]["current_verification_status"], "needs_visual_review")

    def test_review_queue_preserves_completed_review_for_stable_id(self):
        rows = build_review_queue([{
            "topic_id": "book-CH01", "source_pdf": "book.pdf",
            "source_pdf_page": "5", "topic_title": "فصل اول",
            "verification_status": "visually_verified",
        }], [{
            "topic_id": "book-CH01", "reviewed_by": "manual_visual_review",
            "reviewed_at": "2026-12-31", "review_result": "verified",
            "correction_notes": "TOC checked",
        }])
        self.assertEqual(rows[0]["review_result"], "verified")
        self.assertEqual(rows[0]["reviewed_by"], "manual_visual_review")
        self.assertEqual(rows[0]["correction_notes"], "TOC checked")

    def test_review_queue_rejects_duplicate_topic_ids(self):
        topic = {
            "topic_id": "book-CH01", "source_pdf": "book.pdf",
            "topic_title": "فصل اول", "verification_status": "needs_visual_review",
        }
        with self.assertRaisesRegex(ValueError, "duplicate topic_id"):
            build_review_queue([topic, topic])


if __name__ == "__main__":
    unittest.main()
