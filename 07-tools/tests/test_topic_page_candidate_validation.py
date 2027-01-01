import unittest

from scripts.validate_topic_page_candidates import validate_rows


class TopicPageCandidateValidationTests(unittest.TestCase):
    def setUp(self):
        self.catalog = [{"topic_id": "X-CH01", "source_pdf": "book.pdf",
                         "topic_title": "عنوان فصل"}]
        self.row = {"topic_id": "X-CH01", "source_pdf": "book.pdf",
                    "topic_title": "عنوان فصل", "candidate_start_pdf_pages": "9;12",
                    "match_count": "2", "evidence_excerpt": "",
                    "verification_status": "needs_visual_review", "notes": "Review visually."}

    def test_valid_candidate_passes_without_verification(self):
        self.assertEqual(validate_rows([self.row], self.catalog, {"book.pdf"}), [])

    def test_normalizes_arabic_letter_variants(self):
        catalog = [{"topic_id": "AR-01", "source_pdf": "book.pdf",
                    "topic_title": "الدين"}]
        row = dict(self.row, topic_id="AR-01",
                   topic_title="الدین")
        # Arabic yeh (ي) and Persian yeh (ی) normalize to the same title.
        self.assertEqual(validate_rows([row], catalog, {"book.pdf"}), [])

    def test_normalizes_punctuation_and_arabic_variants(self):
        catalog = [{"topic_id": "AR-02", "source_pdf": "book.pdf",
                    "topic_title": "مکة المکرمة و المدینة"}]
        row = dict(self.row, topic_id="AR-02",
                   topic_title="مکة، المکرمة و المدینة")
        self.assertEqual(validate_rows([row], catalog, {"book.pdf"}), [])

    def test_rejects_missing_and_duplicate_topics(self):
        duplicate = dict(self.row, match_count="1")
        errors = validate_rows([self.row, duplicate], self.catalog, {"book.pdf"})
        self.assertTrue(any("duplicate topic_id" in error for error in errors))
        self.assertTrue(any("match_count" in error for error in errors))

    def test_rejects_mismatched_catalog_source_and_title(self):
        row = dict(self.row, source_pdf="other.pdf", topic_title="عنوان اشتباه")
        errors = validate_rows([row], self.catalog, {"book.pdf", "other.pdf"})
        self.assertTrue(any("does not match catalog" in error for error in errors))
        self.assertTrue(any("title does not match" in error for error in errors))

    def test_rejects_bad_page_order_and_premature_verification(self):
        row = dict(self.row, candidate_start_pdf_pages="12;9;9",
                   verification_status="visually_verified")
        errors = validate_rows([row], self.catalog, {"book.pdf"})
        self.assertTrue(any("unique and ascending" in error for error in errors))
        self.assertTrue(any("must remain needs_visual_review" in error for error in errors))

    def test_rejects_unknown_and_missing_topics(self):
        row = dict(self.row, topic_id="UNKNOWN")
        errors = validate_rows([row], self.catalog, {"book.pdf"})
        self.assertTrue(any("unknown topic_id" in error for error in errors))
        self.assertTrue(any("missing candidate row" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
