
from pathlib import Path
import re
import pymupdf


PDF_DIR = Path("data/knowledge_base/candidates")

arabic_pattern = re.compile(r"[\u0600-\u06FF]")


def count_arabic(text: str) -> int:
    return len(arabic_pattern.findall(text))


def inspect_pdf(pdf_path: Path):
    print("\n" + "=" * 85)
    print(f"FILE: {pdf_path.name}")
    print("=" * 85)

    try:
        with pymupdf.open(pdf_path) as pdf:
            print(f"Pages: {len(pdf)}")

            pages_data = []

            for index, page in enumerate(pdf):
                text = page.get_text("text").strip()

                pages_data.append({
                    "page": index + 1,
                    "text": text,
                    "chars": len(text),
                    "arabic": count_arabic(text),
                })

            total_chars = sum(p["chars"] for p in pages_data)
            total_arabic = sum(p["arabic"] for p in pages_data)
            empty_pages = [
                p["page"] for p in pages_data if not p["text"]
            ]

            print(f"Total extracted characters: {total_chars}")
            print(f"Total Arabic characters: {total_arabic}")
            print(f"Empty pages: {empty_pages or 'None'}")

            # First page containing English content
            english_page = next(
                (p for p in pages_data if p["text"]),
                None
            )

            # Page containing the highest amount of Arabic
            arabic_page = max(
                pages_data,
                key=lambda p: p["arabic"],
                default=None
            )

            if english_page:
                print("\n--- ENGLISH SAMPLE ---")
                print(f"Page: {english_page['page']}")
                print(english_page["text"][:1200])

            if arabic_page and arabic_page["arabic"] > 0:
                print("\n--- ARABIC SAMPLE ---")
                print(f"Page: {arabic_page['page']}")
                print(arabic_page["text"][:1800])

    except Exception as error:
        print(f"ERROR: {error}")


def main():
    if not PDF_DIR.exists():
        raise FileNotFoundError(f"Directory not found: {PDF_DIR}")

    pdf_files = sorted(PDF_DIR.glob("*.pdf"))

    if not pdf_files:
        print("No PDF files found.")
        return

    print(f"Found {len(pdf_files)} PDF files.")

    for pdf_path in pdf_files:
        inspect_pdf(pdf_path)


if __name__ == "__main__":
    main()
