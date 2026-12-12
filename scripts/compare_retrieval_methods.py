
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


def print_results(title, results):
    print(f"\n{'-' * 70}")
    print(title)
    print("-" * 70)

    for index, result in enumerate(results, start=1):
        print(f"\nRank #{index}")
        print(f"Source: {result['source']}")
        print(f"Page: {result['page_number']}")
        print(f"Language: {result['language']}")

        if "rrf_score" in result:
            print(f"RRF Score: {result['rrf_score']:.5f}")
            print(f"Dense Rank: {result['dense_rank']}")
            print(f"Sparse Rank: {result['sparse_rank']}")

        elif "score" in result:
            print(f"Score: {result['score']:.4f}")

        print(f"Content: {result['content'][:350]}...")


def main():
    vector_store = VectorStore()
    embedding_service = EmbeddingService(device="cpu")
    bm25_retriever = BM25Retriever()

    hybrid_retriever = HybridRetriever(
        vector_store=vector_store,
        embedding_service=embedding_service,
        bm25_retriever=bm25_retriever
    )

    queries = [
        "I want to return my order and get a refund.",
        "How long does shipping take?",
        "ما المدة اللازمة لاسترداد المبلغ بعد إلغاء الطلب؟",
        "نسيت كلمة المرور ومش قادر أدخل على حسابي."
    ]

    try:
        print("Loading Knowledge Base chunks...")

        chunks = vector_store.get_all_chunks()

        hybrid_retriever.build_index(chunks)

        print(f"Loaded and indexed {len(chunks)} chunks.")

        for query in queries:
            print("\n" + "=" * 70)
            print("QUESTION:", query)
            print("=" * 70)

            query_embedding = embedding_service.embed_query(query)

            dense_results = vector_store.search(
                query_embedding=query_embedding,
                limit=5
            )

            sparse_results = bm25_retriever.search(
                query=query,
                limit=5
            )

            hybrid_results = hybrid_retriever.search(
                query=query,
                limit=5,
                candidate_limit=10
            )

            print_results("DENSE RETRIEVAL", dense_results)
            print_results("SPARSE RETRIEVAL (BM25)", sparse_results)
            print_results("HYBRID RETRIEVAL (RRF)", hybrid_results)

    finally:
        vector_store.close()


if __name__ == "__main__":
    main()
