# Curriculum coverage and verification status

## Snapshot
- Public PDF inventory: 20 textbooks.
- Chapter index: 72 rows across 16 books.
- Separate lesson index: 33 rows across 4 books (Arabic grades 11/12 and Religious Studies grades 11/12).
- Coverage represented in an index: 20 of 20 books.
- All 105 of 105 records are visually verified. This includes all 72 chapter records and all 33 lesson records across the 20 indexed textbooks. The final review batch covered grade 11 Religious Studies, grade 11 Arabic, and the first two grade 11 physics chapters.

## Source of truth
`curriculum-coverage.csv` is a derived inventory cross-check between the resource index and the chapter/lesson indexes. The grade 12 Persian chapter titles were transcribed from the extracted table of contents on PDF pages 5–6; grade 11 physics chapter titles and printed start pages were visually checked on PDF pages 5–6. Grade 11 chemistry chapter titles were checked on PDF page 5, grade 11 geometry chapter titles were corrected and checked on PDF page 5, all five grade 11 calculus chapter titles were checked on PDF page 5, and grade 11 statistics/probability was corrected to four chapters and visually checked on PDF page 5. OCR output is not authoritative and does not count as visual verification.

## Required completion sequence
1. Complete the visual verification phase; all 105 indexed records are now verified.
2. Complete page-range validation and distinguish PDF source pages from printed textbook start pages.
3. Transcribe lesson titles for Persian books only if the study system needs lesson-level granularity; chapter-level coverage is currently indexed.
4. Completed: `topic-resource-map.csv` now maps all 105 verified topics to their source textbooks and TOC pages. Printed start pages are retained in notes; PDF body ranges remain a separate validation task.
5. Add prerequisite edges only when supported by explicit textbook explanations, official curriculum statements, or reviewed educational evidence; sequence alone is insufficient.

## Verification states
- `not_indexed`: no chapter or lesson records exist yet.
- `toc_text_transcribed_needs_visual_review`: text extraction/transcription exists but must not be treated as verified.
- `visually_verified`: confirmed against the actual PDF page image by a reviewer.

Do not promote OCR or inferred content to `visually_verified`. Unknown page ranges and titles must remain unknown.
