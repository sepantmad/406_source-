# Curriculum coverage and verification status

## Snapshot
- Public PDF inventory: 20 textbooks.
- Chapter index: 77 rows across 16 books.
- Separate lesson index: 33 rows across 4 books (Arabic grades 11/12 and Religious Studies grades 11/12).
- Coverage represented in an index: 20 of 20 books.
- 27 of 110 records are visually verified (3 grade 10 chemistry, 7 mathematics, 5 physics, 4 geometry, and 8 grade 11 Persian chapters); 83? no, 75 remain pending visual verification.

## Source of truth
`curriculum-coverage.csv` is a derived inventory cross-check between the resource index and the chapter/lesson indexes. The grade 12 Persian chapter titles were transcribed from the extracted table of contents on PDF pages 5–6. OCR output is not authoritative and does not count as visual verification.

## Required completion sequence
1. Visually verify the remaining 42 chapter titles and 33 lesson titles against the source PDF page images.
2. Verify exact official page ranges only when directly visible in the source.
3. Transcribe lesson titles for Persian books only if the study system needs lesson-level granularity; chapter-level coverage is currently indexed.
4. Build topic-to-resource mappings after titles and page ranges are verified.
5. Add prerequisite edges only when supported by curriculum structure or explicit educational rationale.

## Verification states
- `not_indexed`: no chapter or lesson records exist yet.
- `toc_text_transcribed_needs_visual_review`: text extraction/transcription exists but must not be treated as verified.
- `visually_verified`: confirmed against the actual PDF page image by a reviewer.

Do not promote OCR or inferred content to `visually_verified`. Unknown page ranges and titles must remain unknown.
