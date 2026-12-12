
from pathlib import Path

import pymupdf


PDF_DIR = Path("data/knowledge_base/raw")

# PDF page numbers are 1-based.
TARGET_PAGES = {
    "SL-KB-001": [9, 11],
    "SL-KB-002": [8],
    "SL-KB-003": [9],
    "SL-KB-004": [8],
    "SL-KB-006": [8, 9, 10],
}


def group_words_by_y(words, tolerance=3.0):
    groups = []

    sorted_words = sorted(words, key=lambda w: w[1])

    for word in sorted_words:
        x0, y0, x1, y1, text = word[:5]
        center_y = (y0 + y1) / 2

        matching_group = None

        for group in groups:
            if abs(group["center_y"] - center_y) <= tolerance:
                matching_group = group
                break

        item = {
            "x0": x0,
            "x1": x1,
            "text": text
        }

        if matching_group:
            matching_group["words"].append(item)
        else:
            groups.append({
                "center_y": center_y,
                "words": [item]
            })

    return groups


def inspect_page(pdf_path, page_number):
    doc = pymupdf.open(pdf_path)
    page = doc[page_number - 1]

    words = page.get_text("words")

    arabic_words = [
        word for word in words
        if any("\u0600" <= char <= "\u06FF" for char in word[4])
    ]

    groups = group_words_by_y(arabic_words)

    print("\n" + "=" * 100)
    print(f"{pdf_path.name} | PAGE {page_number}")
    print("=" * 100)

    for group in groups:
        ordered = sorted(
            group["words"],
            key=lambda item: item["x0"],
            reverse=True
        )

        print(f"\nY={group['center_y']:.1f}")

        for item in ordered:
            print(
                f"  X={item['x0']:.1f}-{item['x1']:.1f}"
                f" | {item['text']}"
            )

    doc.close()


def main():
    for document_id, pages in TARGET_PAGES.items():

        matches = list(PDF_DIR.glob(f"{document_id}*.pdf"))

        if not matches:
            print(f"Missing PDF: {document_id}")
            continue

        pdf_path = matches[0]

        for page_number in pages:
            inspect_page(pdf_path, page_number)

    print("\nCOORDINATE INSPECTION COMPLETED")


if __name__ == "__main__":
    main()
