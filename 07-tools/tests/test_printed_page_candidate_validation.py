import unittest

from scripts.validate_printed_page_candidates import validate_rows


class PrintedPageCandidateValidationTests(unittest.TestCase):
    def test_accepts_valid_unverified_candidate(self):
        row = {"topic_id":"X-CH01","source_pdf":"book.pdf","topic_title":"Title",
               "printed_start_page":"22","candidate_pdf_pages":"31;32","match_count":"2",
               "verification_status":"needs_visual_review","notes":"Inspect images."}
        self.assertEqual(validate_rows([row], {"X-CH01"}, {"book.pdf"}), [])

    def test_rejects_premature_verification_and_bad_count(self):
        row = {"topic_id":"X-CH01","source_pdf":"book.pdf","topic_title":"Title",
               "printed_start_page":"22","candidate_pdf_pages":"31;31","match_count":"1",
               "verification_status":"visually_verified","notes":"Inspect images."}
        errors = validate_rows([row], {"X-CH01"}, {"book.pdf"})
        self.assertTrue(any("unique and ascending" in error for error in errors))
        self.assertTrue(any("anchors must remain needs_visual_review" in error for error in errors))

    def test_rejects_unknown_topic_and_pdf(self):
        row = {"topic_id":"UNKNOWN","source_pdf":"missing.pdf","topic_title":"Title",
               "printed_start_page":"0","candidate_pdf_pages":"","match_count":"0",
               "verification_status":"needs_visual_review","notes":"Review."}
        errors = validate_rows([row], {"X-CH01"}, {"book.pdf"})
        self.assertTrue(any("unknown topic_id" in error for error in errors))
        self.assertTrue(any("unknown source PDF" in error for error in errors))
        self.assertTrue(any("printed_start_page must be positive" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
