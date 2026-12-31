"""Render PDF table-of-contents review pages for human visual inspection.

Requires poppler's pdftoppm executable. Reads the committed coverage CSV and
writes JPEG page images only to the workflow artifact directory.
"""
import csv
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COVERAGE = ROOT / "01-resources/pdf-toc-coverage.csv"
OUTPUT = ROOT / "visual-review-pages"


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with COVERAGE.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))

    rendered = 0
    for row in rows:
        pdf = ROOT / row["filename"]
        if not pdf.is_file():
            raise FileNotFoundError(pdf)
        pages = [int(value) for value in row["review_pages"].split(";") if value.strip()]
        for page in pages:
            if page < 1 or page > int(row["page_count"]):
                raise ValueError(f"Invalid page {page} for {pdf.name}")
            prefix = OUTPUT / f"{pdf.stem}-page"
            subprocess.run(
                ["pdftoppm", "-f", str(page), "-l", str(page), "-jpeg",
                 "-r", "95", "-jpegopt", "quality=82", str(pdf), str(prefix)],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
            )
            rendered += 1
    print(f"Rendered {rendered} review pages from {len(rows)} PDFs into {OUTPUT}")


if __name__ == "__main__":
    main()
