
import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent)
)

from app.knowledge_base.document_loader import DocumentLoader
from app.knowledge_base.chunker import TextChunker
from app.knowledge_base.embedding_service import EmbeddingService


RAW_DIR = Path("data/knowledge_base/raw")

loader = DocumentLoader()
chunker = TextChunker()
embedding_service = EmbeddingService(device="cpu")

all_chunks = []

for pdf_path in sorted(RAW_DIR.glob("*.pdf")):
    documents = loader.load_pdf(str(pdf_path))
    chunks = chunker.chunk_documents(documents)
    all_chunks.extend(chunks)

print(f"\nTotal chunks: {len(all_chunks)}")

texts = [
    chunk["content"]
    for chunk in all_chunks
]

vectors = embedding_service.embed_texts(
    texts,
    batch_size=8
)

print("\nEMBEDDING RESULTS")
print("=" * 60)
print("Chunks:", len(all_chunks))
print("Vectors shape:", vectors.shape)
print("Vector dimensions:", vectors.shape[1])
print("First vector sample:", vectors[0][:5])

print("\nEmbedding generation completed successfully!")
