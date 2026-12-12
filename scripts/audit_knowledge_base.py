
import sys
from pathlib import Path
from collections import Counter

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import pymupdf


KB_PATH = PROJECT_ROOT / "data" / "knowledge_base" / "raw"


def detect_language(text):
    arabic = sum(
        "\u0600" <= char <= "\u06FF"
        for char in text
    )

    letters = sum(char.isalpha() for char in text)

    if not letters:
        return "unknown"

    return "ar" if arabic / letters >= 0.3 else "en"


def inspect_page(page):
    data = page.get_text("dict")

    text_blocks = []
    font_sizes = []
    bullet_count = 0

    for block in data["blocks"]:

        if block.get("type") != 0:
            continue

        block_text = []

        for line in block.get("lines", []):

            line_text = "".join(
                span["text"]
                for span in line.get("spans", [])
            ).strip()

            if line_text:
                block_text.append(line_text)

            for span in line.get("spans", []):
                font_sizes.append(span["size"])

        if block_text:
            text_blocks.append(" ".join(block_text))

    full_text = page.get_text("text")

    bullet_count = sum(
        line.strip().startswith(("•", "▪", "●", "-", "–"))
        for line in full_text.splitlines()
    )

    table_count = 0

    try:
        table_count = len(page.find_tables().tables)
    except Exception:
        pass

    largest_fonts = []

    for block in data["blocks"]:

        if block.get("type") != 0:
            continue

        for line in block.get("lines", []):

            for span in line.get("spans", []):

                if span["size"] >= 13:

                    text = span["text"].strip()

                    if text:
                        largest_fonts.append(
                            (round(span["size"], 1), text[:90])
                        )

    return {
        "text": full_text,
        "language": detect_language(full_text),
        "text_blocks": len(text_blocks),
        "table_count": table_count,
        "bullet_count": bullet_count,
        "headings": largest_fonts[:5],
        "characters": len(full_text)
    }


def main():

    pdf_files = sorted(KB_PATH.glob("*.pdf"))

    if not pdf_files:
        print("No PDF files found.")
        return

    print("=" * 100)
    print("KEMET MARKET KNOWLEDGE BASE AUDIT")
    print("PDF files:", len(pdf_files))
    print("=" * 100)

    total_pages = 0

    for pdf_path in pdf_files:

        print("\n" + "#" * 100)
        print("DOCUMENT:", pdf_path.name)
        print("#" * 100)

        with pymupdf.open(pdf_path) as pdf:

            print("Total pages:", len(pdf))

            total_pages += len(pdf)

            language_counts = Counter()
            total_blocks = 0
            total_tables = 0
            total_bullets = 0

            for page_index, page in enumerate(pdf):

                result = inspect_page(page)

                language_counts[result["language"]] += 1
                total_blocks += result["text_blocks"]
                total_tables += result["table_count"]
                total_bullets += result["bullet_count"]

                print(
                    f"\nPage {page_index + 1:02d} | "
                    f"Language: {result['language']} | "
                    f"Chars: {result['characters']} | "
                    f"Blocks: {result['text_blocks']} | "
                    f"Tables: {result['table_count']} | "
                    f"Bullets: {result['bullet_count']}"
                )

                if result["headings"]:
                    print("  Large text spans:")

                    for size, heading in result["headings"]:
                        print(f"    [{size}] {heading}")

            print("\nDOCUMENT SUMMARY")
            print("Languages:", dict(language_counts))
            print("Total text blocks:", total_blocks)
            print("Detected tables:", total_tables)
            print("Bullet lines:", total_bullets)

    print("\n" + "=" * 100)
    print("TOTAL PAGES:", total_pages)
    print("=" * 100)


if __name__ == "__main__":
    main()
