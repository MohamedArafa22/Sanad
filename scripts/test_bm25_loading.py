
import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent)
)

from app.retrieval.vector_store import VectorStore
from app.retrieval.bm25_retriever import BM25Retriever


def main():
    vector_store = VectorStore()
    retriever = BM25Retriever()

    queries = [
        "I want to return my order and get a refund.",
        "How long does shipping take?",
        "ما المدة اللازمة لاسترداد المبلغ بعد إلغاء الطلب؟",
        "نسيت كلمة المرور ومش قادر أدخل على حسابي."
    ]

    try:
        print("Loading chunks from Qdrant...")

        chunks = vector_store.get_all_chunks()

        print(f"Total chunks loaded: {len(chunks)}")

        retriever.build_index(chunks)

        print("BM25 index built successfully!")

        for query in queries:
            print("\n" + "=" * 70)
            print("QUESTION:", query)
            print("=" * 70)

            results = retriever.search(
                query=query,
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
