
import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent)
)

from app.knowledge_base.document_loader import DocumentLoader
from app.knowledge_base.chunker import TextChunker


RAW_DIR = Path("data/knowledge_base/raw")

loader = DocumentLoader()

chunker = TextChunker(
    chunk_size=1000,
    chunk_overlap=150
)

all_chunks = []

for pdf_path in sorted(RAW_DIR.glob("*.pdf")):

    documents = loader.load_pdf(str(pdf_path))

    chunks = chunker.chunk_documents(documents)

    all_chunks.extend(chunks)

    print("\n" + "=" * 70)
    print(f"FILE: {pdf_path.name}")
    print("=" * 70)
    print(f"Pages: {len(documents)}")
    print(f"Chunks: {len(chunks)}")

print("\n" + "=" * 70)
print("FINAL CHUNKING SUMMARY")
print("=" * 70)

print(f"Total chunks: {len(all_chunks)}")

for language in ["en", "ar", "unknown"]:
    count = sum(
        chunk["language"] == language
        for chunk in all_chunks
    )
    print(f"{language.upper()} chunks: {count}")

if all_chunks:
    print("\nSAMPLE CHUNKS")
    print("=" * 70)

    for chunk in all_chunks[:3]:
        print(f"\nSource: {chunk['source']}")
        print(f"Page: {chunk['page_number']}")
        print(f"Index: {chunk['chunk_index']}")
        print(f"Language: {chunk['language']}")
        print(f"Length: {len(chunk['content'])}")
        print(f"Content:\n{chunk['content'][:500]}")
