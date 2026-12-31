# Curriculum coverage and verification status

## Snapshot
- Public PDF inventory: 20 textbooks.
- Chapter index: 60 rows across 15 books.
- Separate lesson index: 33 rows across 4 books (Arabic grades 11/12 and Religious Studies grades 11/12).
- Coverage represented in an index: 19 of 20 books.
- Missing index: grade 12 Persian (`C112201.pdf`).
- All transcribed chapter and lesson titles remain pending visual verification.

## Source of truth
`curriculum-coverage.csv` is a derived inventory cross-check between the resource index and chapter/lesson indexes. It does not claim OCR output is authoritative. Counts are current at the time of this commit and should be regenerated after index changes.

## Required completion sequence
1. Extract the grade 12 Persian table of contents and transcribe its chapter titles.
2. Visually verify all 60 chapter titles and 33 lesson titles against the source PDF page images.
3. Verify exact official page ranges only when directly visible in the source.
4. Build topic-to-resource mappings after titles and page ranges are verified.
5. Add prerequisite edges only when supported by curriculum structure or explicit educational rationale.

## Verification states
- `not_indexed`: no chapter or lesson records exist yet.
- `toc_text_transcribed_needs_visual_review`: text extraction/transcription exists but must not be treated as verified.
- `visually_verified`: confirmed against the actual PDF page image by a reviewer.

Do not promote OCR or inferred content to `visually_verified`. Unknown page ranges and titles must remain unknown.
