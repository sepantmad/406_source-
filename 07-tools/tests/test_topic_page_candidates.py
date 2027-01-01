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
            FakePage(("متن درس و مثال " * 40) + "حرکت بر خط راست"),
            FakePage("ادامه متن با عنوان حرکت بر خط راست در ابتدای بخش"),
        ]


class TopicPageCandidateTests(unittest.TestCase):
    def test_normalize_handles_persian_variants_and_spacing(self):
        self.assertEqual(normalize("آب، آهنگ‌ زندگی"), normalize("آب آهنگ زندگی"))

    def test_search_keeps_heading_position_matches_unverified(self):
        topics = [{"topic_id": "X-CH01", "source_pdf": "x.pdf",
                   "topic_title": "حرکت بر خط راست"}]
        rows, pages = locate_topics("ignored.pdf", topics, FakeReader)
        self.assertEqual(pages, 11)
        self.assertEqual(rows[0]["candidate_start_pdf_pages"], "9;11")
        self.assertEqual(rows[0]["verification_status"], "needs_visual_review")
        self.assertEqual(rows[0]["evidence_excerpt"], "")

    def test_body_mentions_later_on_page_are_ignored(self):
        class Reader:
            def __init__(self, _path):
                self.pages = [FakePage("front") for _ in range(8)] + [
                    FakePage(("تمرین و مثال، متن بدنه " * 30) + "حرکت بر خط راست در میانه متن")
                ]
        topic = [{"topic_id":"X","source_pdf":"x.pdf","topic_title":"حرکت بر خط راست"}]
        rows, _ = locate_topics("ignored.pdf", topic, Reader)
        self.assertEqual(rows[0]["match_count"], "0")
        self.assertIn("No title occurrence", rows[0]["notes"])

    def test_no_match_is_explicit(self):
        topics = [{"topic_id": "X-CH01", "source_pdf": "x.pdf",
                   "topic_title": "عنوان ناموجود"}]
        rows, _ = locate_topics("ignored.pdf", topics, FakeReader)
        self.assertEqual(rows[0]["candidate_start_pdf_pages"], "")
        self.assertIn("No title occurrence", rows[0]["notes"])


if __name__ == "__main__":
    unittest.main()
