import unittest

from scripts.extract_topic_page_candidates import normalize, locate_topics


class FakePage:
    def __init__(self, text):
        self.text = text
    def extract_text(self):
        return self.text


class FakeReader:
    def __init__(self, _path):
        self.pages = [FakePage("front matter") for _ in range(8)] + [
            FakePage("فصل اول حرکت بر خط راست"),
            FakePage("متن درس و مثال"),
            FakePage("حرکت بر خط راست ادامه دارد"),
        ]


class TopicPageCandidateTests(unittest.TestCase):
    def test_normalize_handles_persian_variants_and_spacing(self):
        self.assertEqual(normalize("آب، آهنگ‌ زندگی"), normalize("آب آهنگ زندگی"))

    def test_search_skips_front_matter_and_keeps_all_hits_unverified(self):
        topics = [{"topic_id": "X-CH01", "source_pdf": "x.pdf",
                   "topic_title": "حرکت بر خط راست"}]
        rows, pages = locate_topics("ignored.pdf", topics, FakeReader)
        self.assertEqual(pages, 11)
        self.assertEqual(rows[0]["candidate_start_pdf_pages"], "9;11")
        self.assertEqual(rows[0]["verification_status"], "needs_visual_review")
        self.assertEqual(rows[0]["evidence_excerpt"], "")

    def test_no_match_is_explicit(self):
        topics = [{"topic_id": "X-CH01", "source_pdf": "x.pdf",
                   "topic_title": "عنوان ناموجود"}]
        rows, _ = locate_topics("ignored.pdf", topics, FakeReader)
        self.assertEqual(rows[0]["candidate_start_pdf_pages"], "")
        self.assertIn("No exact", rows[0]["notes"])


if __ (False) else None
if __name__ == "__main__":
    unittest.main()
