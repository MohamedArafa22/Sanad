
from pathlib import Path
import pymupdf
import pymupdf4llm

PDF_DIR = Path("data/knowledge_base/candidates")

# Page numbers below are human-readable (start from 1).
TEST_PAGES = {
    "SL-KB-001": 8,
    "SL-KB-002": 8,
    "SL-KB-003": 7,
    "SL-KB-004": 9,
    "SL-KB-005": 7,
    "SL-KB-006": 10,
}


def main():
    for document_id, page_number in TEST_PAGES.items():

        pdf_path = next(PDF_DIR.glob(f"{document_id}*.pdf"))

        print("\n" + "=" * 90)
        print(f"{document_id} | PAGE {page_number}")
        print("=" * 90)

        with pymupdf.open(pdf_path) as pdf:
            page = pdf[page_number - 1]

            standard = page.get_text("text")
            sorted_text = page.get_text("text", sort=True)

        print("\n--- 1. STANDARD EXTRACTION ---")
        print(standard)

        print("\n--- 2. SORTED EXTRACTION ---")
        print(sorted_text)

        print("\n--- 3. PYMUPDF4LLM EXTRACTION ---")
        markdown = pymupdf4llm.to_markdown(
            str(pdf_path),
            pages=[page_number - 1]
        )
        print(markdown)


if __name__ == "__main__":
    main()
