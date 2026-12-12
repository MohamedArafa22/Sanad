
from pathlib import Path

from app.knowledge_base.document_loader import DocumentLoader


RAW_DIR = Path("data/knowledge_base/raw")

loader = DocumentLoader()

pdf_files = sorted(RAW_DIR.glob("*.pdf"))

if not pdf_files:
    raise RuntimeError("No PDF files found.")

print(f"Found {len(pdf_files)} PDF files.\n")

for pdf_path in pdf_files:
    print("=" * 70)
    print(f"FILE: {pdf_path.name}")

    try:
        pages = loader.load_pdf(str(pdf_path))

        total_chars = sum(
            len(page["text"]) for page in pages
        )

        print(f"Extracted pages: {len(pages)}")
        print(f"Total characters: {total_chars}")

        print("\nFirst extracted page:")
        print(pages[0]["text"][:1000])

        print("\nLast extracted page:")
        print(pages[-1]["text"][:500])

    except Exception as error:
        print(f"ERROR: {error}")

    print()
