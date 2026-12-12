
import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent)
)

from app.knowledge_base.embedding_service import EmbeddingService
from app.retrieval.vector_store import VectorStore
from app.retrieval.bm25_retriever import BM25Retriever
from app.retrieval.hybrid_retriever import HybridRetriever
from app.retrieval.context_builder import ContextBuilder


def main():
    vector_store = VectorStore()
    embedding_service = EmbeddingService(device="cpu")
    bm25_retriever = BM25Retriever()
    context_builder = ContextBuilder(
        max_context_chunks=5
    )

    hybrid_retriever = HybridRetriever(
        vector_store=vector_store,
        embedding_service=embedding_service,
        bm25_retriever=bm25_retriever
    )

    query = "I want to return my order and get a refund."

    try:
        print("Loading Knowledge Base...")

        chunks = vector_store.get_all_chunks()
        hybrid_retriever.build_index(chunks)

        print(f"Loaded {len(chunks)} chunks.")

        print("\nSearching with Hybrid Retrieval...")

        retrieved_chunks = hybrid_retriever.search(
            query=query,
            limit=5,
            candidate_limit=10
        )

        print(
            f"Retrieved {len(retrieved_chunks)} chunks."
        )

        print("\nBuilding Context...")

        result = context_builder.build(
            retrieved_chunks
        )

        print("\n" + "=" * 70)
        print("GENERATED CONTEXT")
        print("=" * 70)

        print(result["context"])

        print("\n" + "=" * 70)
        print("SOURCES")
        print("=" * 70)

        for source in result["sources"]:
            print(
                f"Document: {source['source']} | "
                f"Page: {source['page_number']}"
            )

    finally:
        vector_store.close()


if __name__ == "__main__":
    main()
