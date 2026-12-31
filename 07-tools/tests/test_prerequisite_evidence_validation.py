import unittest

from scripts.validate_prerequisite_evidence import validate_rows


class PrerequisiteEvidenceValidationTests(unittest.TestCase):
    def test_valid_candidate_passes_but_remains_unverified(self):
        rows = [{
            "source_pdf": "book.pdf", "pdf_page": "3",
            "evidence_type": "explicit_prerequisite",
            "matched_phrase": "پیش نیاز", "context": "پیش نیاز این مبحث",
            "review_status": "needs_review", "review_notes": "",
        }]
        self.assertEqual(validate_rows(rows, {"book.pdf"}), [])

    def test_rejects_unknown_pdf_and_invalid_page(self):
        rows = [{
            "source_pdf": "missing.pdf", "pdf_page": "zero",
            "evidence_type": "explicit_prerequisite",
            "matched_phrase": "پیش نیاز", "context": "context",
            "review_status": "needs_review", "review_notes": "",
        }]
        errors = validate_rows(rows, {"book.pdf"})
        self.assertTrue(any("unknown source PDF" in error for error in errors))
        self.assertTrue(any("positive integer" in error for error in errors))

    def test_rejects_premature_verification(self):
        rows = [{
            "source_pdf": "book.pdf", "pdf_page": "3",
            "evidence_type": "recall_reference",
            "matched_phrase": "یادآوری", "context": "context",
            "review_status": "verified", "review_notes": "",
        }]
        self.assertTrue(any("must remain needs_review" in error for error in validate_rows(rows, {"book.pdf"})))


if __name__ == "__main__":
    unittest.main()
