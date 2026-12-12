
import sys
from pathlib import Path

# Add project root to Python path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.retrieval.vector_store import VectorStore
from app.retrieval.bm25_retriever import BM25Retriever


vector_store = VectorStore()
bm25_retriever = BM25Retriever()

try:
    qdrant_documents = vector_store.get_all_chunks()

    bm25_retriever.build_index(qdrant_documents)

    qdrant_ids = [
        str(doc["id"])
        for doc in qdrant_documents
    ]

    bm25_ids = [
        str(doc["id"])
        for doc in bm25_retriever.documents
    ]

    qdrant_set = set(qdrant_ids)
    bm25_set = set(bm25_ids)

    print("=" * 60)
    print("RETRIEVAL CONSISTENCY CHECK")
    print("=" * 60)

    print("Qdrant documents:", len(qdrant_ids))
    print("BM25 documents:", len(bm25_ids))

    print("Qdrant unique IDs:", len(qdrant_set))
    print("BM25 unique IDs:", len(bm25_set))

    print("IDs missing from BM25:", len(qdrant_set - bm25_set))
    print("IDs missing from Qdrant:", len(bm25_set - qdrant_set))

    print("Duplicate Qdrant IDs:", len(qdrant_ids) - len(qdrant_set))
    print("Duplicate BM25 IDs:", len(bm25_ids) - len(bm25_set))

    print("Same IDs:", qdrant_set == bm25_set)

    print("=" * 60)

finally:
    vector_store.close()
