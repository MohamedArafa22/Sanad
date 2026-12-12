
from pathlib import Path
import pymupdf


PDF_DIR = Path("data/knowledge_base/raw")


def count_arabic(text):
    return sum(
        1 for char in text
        if "\u0600" <= char <= "\u06FF"
    )


for pdf_path in sorted(PDF_DIR.glob("*.pdf")):
    print("\n" + "=" * 70)
    print(f"FILE: {pdf_path.name}")

    try:
        with pymupdf.open(pdf_path) as pdf:
            print(f"Total pages: {len(pdf)}")

            for index, page in enumerate(pdf):
                text = page.get_text("text").strip()
                arabic_count = count_arabic(text)

                print(
                    f"\nPage {index + 1}: "
                    f"{len(text)} characters | "
                    f"{arabic_count} Arabic characters"
                )

                if arabic_count > 0:
                    first_arabic_index = next(
                        i for i, char in enumerate(text)
                        if "\u0600" <= char <= "\u06FF"
                    )

                    start = max(0, first_arabic_index - 150)
                    end = min(len(text), first_arabic_index + 1000)

                    print("Arabic extraction sample:")
                    print(text[start:end])

    except Exception as error:
        print(f"ERROR: {error}")
