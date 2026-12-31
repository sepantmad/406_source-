import unittest

from scripts.scan_prerequisite_evidence import find_evidence


class PrerequisiteEvidenceTests(unittest.TestCase):
    def test_finds_explicit_prerequisite_phrase(self):
        rows = find_evidence("پیش‌نیاز این مبحث، آشنایی با معادله است.")
        self.assertTrue(any(row["evidence_type"] == "explicit_prerequisite" for row in rows))
        self.assertIn("معادله", rows[0]["context"])

    def test_finds_recall_reference_as_candidate_only(self):
        rows = find_evidence("آنچه در سال گذشته آموخته‌اید را به خاطر آورید.")
        kinds = {row["evidence_type"] for row in rows}
        self.assertIn("recall_reference", kinds)
        self.assertIn("prior_learning_reference", kinds)

    def test_ignores_unrelated_text(self):
        self.assertEqual(find_evidence("این فصل درباره حرکت است."), [])


if __name__ == "__main__":
    unittest.main()
