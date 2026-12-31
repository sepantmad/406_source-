# Curriculum coverage and verification status

## Snapshot
- Public PDF inventory: 20 textbooks.
- Chapter index: 52 rows across 14 books.
- Separate lesson index: 11 rows across the grade 11 and grade 12 Arabic books.
- Coverage represented in an index: 16 of 20 books.
- Missing indexes: Persian and Religious Studies for grades 11 and 12 (4 books).
- Every transcribed chapter/lesson title remains pending visual verification.

## Source of truth
`curriculum-coverage.csv` is a derived inventory cross-check between the resource index and the chapter/lesson indexes. It does not claim that OCR output is authoritative. Counts are current at the time of this commit and should be regenerated after index changes.

## Required completion sequence
1. Extract TOC candidates for the four missing books.
2. Transcribe every visible chapter/unit title and source page.
3. Visually verify all 20 books against the source PDFs.
4. Record official start/end page ranges only when directly verified.
5. Build topic-to-resource mappings after titles and page ranges are verified.
6. Add prerequisite edges only when supported by curriculum structure or explicit educational rationale.

## Verification states
- `not_indexed`: no chapter or lesson records exist yet.
- `toc_text_transcribed_needs_visual_review`: text extraction/transcription exists but must not be treated as verified.
- `visually_verified`: confirmed against the actual PDF page image by a reviewer.

Do not promote OCR or inferred content to `visually_verified`. Unknown page ranges and titles must remain unknown.
