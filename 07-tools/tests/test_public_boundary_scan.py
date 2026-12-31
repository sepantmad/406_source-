import tempfile
import unittest
from pathlib import Path

from scripts.scan_public_boundary import scan


class PublicBoundaryScanTests(unittest.TestCase):
    def test_clean_repository_passes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text("Generic study engine documentation")
            self.assertEqual(scan(root), [])

    def test_detects_common_token(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "sample.txt").write_text("token=ghp_" + "A" * 36)
            self.assertTrue(scan(root))

    def test_detects_private_data_path(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "learner-profile.json").write_text("{}")
            self.assertTrue(scan(root))


if __name__ == "__main__":
    unittest.main()
