# Visual review protocol for the 101-topic curriculum catalog

## Purpose
The topic catalog was transcribed from extracted PDF table-of-contents text. OCR and extracted text can contain ordering, spelling, or page-number errors. No entry is officially verified until a person checks the source PDF page image.

## Review procedure
1. Open the exact PDF listed in the queue.
2. Inspect the page listed in `source_pdf_page`; if the table of contents continues, inspect adjacent pages too.
3. Compare the full title, grade, subject, chapter/lesson number, and printed start page against the source.
4. Mark `review_result` as `verified`, `corrected`, or `unreadable`.
5. Fill `reviewed_by` and `reviewed_at`; record corrections in `correction_notes`.
6. Apply corrections to the canonical chapter/lesson index and regenerate the topic catalog and queue.
7. Only set canonical `verification_status` to `visually_verified` after the review evidence is clear.

## Rules
- Never infer a missing word or page number from context.
- Do not mark OCR output as verified.
- Preserve the original transcription in Git history.
- For a disagreement, record both the current text and the proposed correction in notes until resolved.
- Keep this queue generic; do not put learner scores, study notes, or private comments here.

## Current status
All 101 entries are pending visual review. The queue is a worklist, not evidence that verification has happened.
