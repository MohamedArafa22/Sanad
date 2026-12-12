
from app.knowledge_base.embedding_service import EmbeddingService
from app.retrieval.vector_store import VectorStore
from app.retrieval.bm25_retriever import BM25Retriever
from app.retrieval.hybrid_retriever import HybridRetriever


QUERIES = [
    "I want to return my order and get a refund.",
    "How long does shipping take?",
    "ما المدة اللازمة لاسترداد المبلغ بعد إلغاء الطلب؟",
    "نسيت كلمة المرور ومش قادر أدخل على حسابي."
]

CANDIDATE_LIMIT = 10
FINAL_LIMIT = 5


def print_results(title, results):
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)

    for rank, result in enumerate(results, start=1):
        print(f"\nRank: {rank}")
        print(f"ID: {result.get('id')}")
        print(f"Source: {result.get('source')}")
        print(f"Page: {result.get('page_number')}")
        print(f"Type: {result.get('content_type')}")
        print(f"Score: {result.get('score')}")
        print(f"Dense Rank: {result.get('dense_rank')}")
        print(f"Sparse Rank: {result.get('sparse_rank')}")
        print(f"RRF Score: {result.get('rrf_score')}")

        content = result.get("content", "")
        print(f"Content: {str(content)[:350]}")


def main():
    vector_store = VectorStore()
    embedding_service = EmbeddingService(device="cpu")
    bm25_retriever = BM25Retriever()

    hybrid_retriever = HybridRetriever(
        vector_store=vector_store,
        embedding_service=embedding_service,
        bm25_retriever=bm25_retriever
    )

    try:
        print("Loading Knowledge Base...")
        chunks = vector_store.get_all_chunks()

        hybrid_retriever.build_index(chunks)

        print(f"Loaded chunks: {len(chunks)}")

        for query_number, query in enumerate(QUERIES, start=1):

            print("\n\n" + "#" * 100)
            print(f"QUERY {query_number}: {query}")
            print("#" * 100)

            embedding = embedding_service.embed_query(query)

            dense_results = vector_store.search(
                query_embedding=embedding,
                limit=CANDIDATE_LIMIT
            )

            sparse_results = bm25_retriever.search(
                query=query,
                limit=CANDIDATE_LIMIT
            )

            hybrid_results = hybrid_retriever.search(
                query=query,
                limit=FINAL_LIMIT,
                candidate_limit=CANDIDATE_LIMIT
            )

            print_results("DENSE RESULTS", dense_results)
            print_results("BM25 RESULTS", sparse_results)
            print_results("HYBRID FINAL RESULTS", hybrid_results)

    finally:
        vector_store.close()


if __name__ == "__main__":
    main()
