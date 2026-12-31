import unittest

from scripts.build_topic_catalog import build


class TopicCatalogTests(unittest.TestCase):
    def test_builds_stable_unique_ids(self):
        chapters = [{
            "source_pdf": "C112201.pdf",
            "grade": "دوازدهم",
            "subject": "فارسی",
            "chapter_number": "1",
            "chapter_title": "ادبیات تعلیمی",
            "source_pdf_page": "11",
            "verification_status": "toc_text_transcribed_needs_visual_review",
        }]
        lessons = [{
            "source_pdf": "C111206.pdf",
            "grade": "یازدهم",
            "subject": "عربی",
            "unit_number": "1",
            "unit_title": "درس اول",
            "source_pdf_page": "5",
            "verification_status": "toc_text_transcribed_needs_visual_review",
        }]
        rows = build(chapters, lessons)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["topic_id"], "C111206-LE01")
        self.assertEqual(rows[1]["topic_id"], "C112201-CH01")
        self.assertTrue(all(
            row["prerequisites_status"] == "not_defined_pending_curriculum_review"
            for row in rows
        ))


if __name__ == "__main__":
    unittest.main()
