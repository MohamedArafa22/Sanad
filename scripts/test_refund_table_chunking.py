
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.knowledge_base.document_loader import DocumentLoader
from app.knowledge_base.chunker import TextChunker


pdf_path = (
    PROJECT_ROOT
    / "data/knowledge_base/raw/"
    / "SL-KB-003 - Payment & Billing Policy.pdf"
)

loader = DocumentLoader()
chunker = TextChunker(
    chunk_size=1000,
    chunk_overlap=150
)

documents = loader.load_pdf(str(pdf_path))

page_9 = [
    document
    for document in documents
    if document["page_number"] == 9
]

chunks = chunker.chunk_documents(page_9)

print("=" * 90)
print("REFUND TABLE CHUNKING TEST")
print("=" * 90)

print("Number of chunks:", len(chunks))

for chunk in chunks:

    print("\n" + "=" * 90)
    print("Chunk index:", chunk["chunk_index"])
    print("Language:", chunk["language"])
    print("=" * 90)

    print(chunk["content"])

    if "جدول مدد استرداد المدفوعات" in chunk["content"]:
        print("\n>>> STRUCTURED REFUND TABLE FOUND IN THIS CHUNK")
