
import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent)
)

from app.knowledge_base.embedding_service import EmbeddingService
from app.retrieval.vector_store import VectorStore


def main():
    embedding_service = EmbeddingService(device="cpu")
    vector_store = VectorStore()

    queries = [
        "I want to return my order and get a refund.",
        "How long does shipping take?",
        "ما المدة اللازمة لاسترداد المبلغ بعد إلغاء الطلب؟",
        "نسيت كلمة المرور ومش قادر أدخل على حسابي."
    ]

    try:
        for query in queries:
            print("\n" + "=" * 70)
            print("QUESTION:", query)
            print("=" * 70)

            query_embedding = embedding_service.embed_query(query)

            results = vector_store.search(
                query_embedding=query_embedding,
                limit=3
            )

            if not results:
                print("No results found.")
                continue

            for index, result in enumerate(results, start=1):
                print(f"\nResult #{index}")
                print(f"Score: {result['score']:.4f}")
                print(f"Source: {result['source']}")
                print(f"Page: {result['page_number']}")
                print(f"Language: {result['language']}")
                print(f"Content:\n{result['content']}")

    finally:
        vector_store.close()


if __name__ == "__main__":
    main()
