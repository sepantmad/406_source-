# Curriculum coverage and verification status

## Snapshot
- Public PDF inventory: 20 textbooks.
- Chapter index: 71 rows across 16 books.
- Separate lesson index: 33 rows across 4 books (Arabic grades 11/12 and Religious Studies grades 11/12).
- Coverage represented in an index: 20 of 20 books.
- 52 of 105 records are visually verified (19 grade 10 chapters, 8 grade 11 Persian chapters, 8 grade 12 Persian chapters, 2 grade 11 physics chapters, 3 grade 11 chemistry chapters, 3 grade 11 geometry chapters, 5 grade 11 calculus chapters, and 4 grade 11 statistics/probability chapters); 53 remain pending visual verification.

## Source of truth
`curriculum-coverage.csv` is a derived inventory cross-check between the resource index and the chapter/lesson indexes. The grade 12 Persian chapter titles were transcribed from the extracted table of contents on PDF pages 5–6; grade 11 physics chapter titles and printed start pages were visually checked on PDF pages 5–6. Grade 11 chemistry chapter titles were checked on PDF page 5, grade 11 geometry chapter titles were corrected and checked on PDF page 5, all five grade 11 calculus chapter titles were checked on PDF page 5, and grade 11 statistics/probability was corrected to four chapters and visually checked on PDF page 5. OCR output is not authoritative and does not count as visual verification.

## Required completion sequence
1. Visually verify the remaining 34 chapter titles and 33 lesson titles against the source PDF page images.
2. Verify exact official page ranges only when directly visible in the source.
3. Transcribe lesson titles for Persian books only if the study system needs lesson-level granularity; chapter-level coverage is currently indexed.
4. Build topic-to-resource mappings after titles and page ranges are verified.
5. Add prerequisite edges only when supported by curriculum structure or explicit educational rationale.

## Verification states
- `not_indexed`: no chapter or lesson records exist yet.
- `toc_text_transcribed_needs_visual_review`: text extraction/transcription exists but must not be treated as verified.
- `visually_verified`: confirmed against the actual PDF page image by a reviewer.

Do not promote OCR or inferred content to `visually_verified`. Unknown page ranges and titles must remain unknown.
