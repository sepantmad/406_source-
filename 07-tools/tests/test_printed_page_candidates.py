import unittest

from scripts.extract_printed_page_candidates import (
    build_printed_page_map,
    extract_printed_start,
    locate_page_anchors,
    page_has_isolated_number,
)


class FakePage:
    def __init__(self, text):
        self.text = text
    def extract_text(self):
        return self.text


class FakeReader:
    def __init__(self, _path):
        self.pages = [
            FakePage("عنوان فصل\\n22\\nمتن"),
            FakePage("در صفحه 22 این مفهوم را می‌خوانیم"),
            FakePage("متن صفحه\\n٢٣"),
            FakePage("صفحه 24"),
        ]


class PrintedPageCandidateTests(unittest.TestCase):
    def test_extracts_printed_page_from_notes(self):
        self.assertEqual(extract_printed_start("صفحه آغاز چاپی فصل: 52؛ تأیید شد."), 52)
        self.assertIsNone(extract_printed_start("صفحه فهرست PDF: 5"))

    def test_builds_map_from_chapter_and_lesson_indexes(self):
        chapters = [{"source_pdf": "a.pdf", "chapter_number": "2",
                     "notes": "صفحه آغاز چاپی فصل: 22"}]
        lessons = [{"source_pdf": "b.pdf", "unit_number": "3",
                    "notes": "صفحه آغاز چاپی درس: 33"}]
        result = build_printed_page_map(chapters, lessons)
        self.assertEqual(result[("a.pdf", "chapter", "2")], 22)
        self.assertEqual(result[("b.pdf", "lesson", "3")], 33)

    def test_uses_unique_lesson_start_pages_but_ignores_repeated_toc_page(self):
        lessons = [
            {"source_pdf":"a.pdf","unit_number":"1","source_pdf_page":"6","notes":"TOC PDF page 5"},
            {"source_pdf":"a.pdf","unit_number":"2","source_pdf_page":"18","notes":"TOC PDF page 5"},
            {"source_pdf":"b.pdf","unit_number":"1","source_pdf_page":"5","notes":"TOC PDF page 5"},
            {"source_pdf":"b.pdf","unit_number":"2","source_pdf_page":"5","notes":"TOC PDF page 5"},
        ]
        result = build_printed_page_map([], lessons)
        self.assertEqual(result[("a.pdf","lesson","1")], 6)
        self.assertEqual(result[("a.pdf","lesson","2")], 18)
        self.assertNotIn(("b.pdf","lesson","1"), result)


    def test_matches_only_isolated_page_number(self):
        self.assertTrue(page_has_isolated_number("عنوان فصل\\n22\\nمتن", 22))
        self.assertFalse(page_has_isolated_number("در صفحه 22 این مفهوم", 22))
        self.assertTrue(page_has_isolated_number("صفحه\\n٢٣", 23))

    def test_locates_candidate_pdf_pages_without_verifying_them(self):
        self.assertEqual(locate_page_anchors("ignored.pdf", 22, FakeReader), [1])


if __name__ == "__main__":
    unittest.main()
