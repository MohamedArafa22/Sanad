
from pathlib import Path

import pymupdf


PDF_DIR = Path("data/knowledge_base/raw")


def is_arabic(text: str) -> bool:
    return any("\u0600" <= char <= "\u06FF" for char in text)


def audit_pdf(pdf_path: Path):
    print("\n" + "=" * 100)
    print(f"DOCUMENT: {pdf_path.name}")
    print("=" * 100)

    doc = pymupdf.open(pdf_path)

    for page_index, page in enumerate(doc):
        text = page.get_text("text")
        arabic_chars = sum(
            "\u0600" <= char <= "\u06FF"
            for char in text
        )

        if arabic_chars == 0:
            continue

        words = page.get_text("words")
        drawings = page.get_drawings()

        # Group words by their PDF line identifiers.
        lines = {}

        for word in words:
            x0, y0, x1, y1, value, block_no, line_no, word_no = word
            key = (block_no, line_no)

            lines.setdefault(key, []).append({
                "x": x0,
                "y": y0,
                "text": value
            })

        print(f"\nPage: {page_index + 1}")
        print(f"Arabic characters: {arabic_chars}")
        print(f"Total words: {len(words)}")
        print(f"Text blocks: {len(page.get_text('blocks'))}")
        print(f"Drawing objects: {len(drawings)}")
        print("-" * 80)

        print("TEXT PREVIEW:")
        print(text[:350].replace("\n", " "))

        print("\nWORD POSITION PREVIEW:")

        for key, line_words in list(lines.items())[:12]:
            line_words.sort(key=lambda item: item["x"], reverse=True)

            line_text = " | ".join(
                item["text"] for item in line_words
            )

            y_position = round(line_words[0]["y"], 1)

            print(f"Y={y_position}: {line_text}")

    doc.close()


def main():
    pdf_files = sorted(PDF_DIR.glob("SL-KB-*.pdf"))

    if not pdf_files:
        print(f"No PDFs found in: {PDF_DIR}")
        return

    for pdf_path in pdf_files:
        audit_pdf(pdf_path)

    print("\n" + "=" * 100)
    print("ARABIC LAYOUT AUDIT COMPLETED")
    print("=" * 100)


if __name__ == "__main__":
    main()

