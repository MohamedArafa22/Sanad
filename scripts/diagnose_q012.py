
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.retrieval.vector_store import VectorStore
from app.retrieval.bm25_retriever import BM25Retriever
from app.retrieval.hybrid_retriever import HybridRetriever
from app.knowledge_base.embedding_service import EmbeddingService


QUERY = (
    "How long is Kemet Credit valid and what happens if there "
    "are more than 5 change-of-mind returns in 90 days?"
)

TARGET_PAGES = {2, 5}
TARGET_SOURCE = "SL-KB-001 - Refund & Returns Policy.pdf"


def print_results(title, results):
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)

    for rank, result in enumerate(results, start=1):
        source = result.get("source")
        page = result.get("page_number")
        chunk_id = result.get("id")

        print(f"\nRank: {rank}")
        print(f"ID: {chunk_id}")
        print(f"Source: {source}")
        print(f"Page: {page}")

        if "dense_score" in result:
            print("Dense score:", result.get("dense_score"))

        if "sparse_score" in result:
            print("Sparse score:", result.get("sparse_score"))

        if "rrf_score" in result:
            print("RRF score:", result.get("rrf_score"))

        if "score" in result:
            print("Score:", result.get("score"))

        is_target = (
            source == TARGET_SOURCE
            and page in TARGET_PAGES
        )
        print("GROUND TRUTH MATCH:", is_target)

        content = result.get("content", "")
        print("Content:", str(content)[:350])


vector_store = VectorStore()
embedding_service = EmbeddingService(device="cpu")
bm25_retriever = BM25Retriever()

try:
    documents = vector_store.get_all_chunks()

    bm25_retriever.build_index(documents)

    hybrid_retriever = HybridRetriever(
        vector_store=vector_store,
        embedding_service=embedding_service,
        bm25_retriever=bm25_retriever
    )

    query_embedding = embedding_service.embed_query(QUERY)

    dense_results = vector_store.search(
        query_embedding=query_embedding,
        limit=20
    )

    sparse_results = bm25_retriever.search(
        query=QUERY,
        limit=20
    )

    hybrid_results = hybrid_retriever.search(
        query=QUERY,
        limit=5,
        candidate_limit=20
    )

    print("QUERY:", QUERY)
    print("TARGET:", TARGET_SOURCE, "Pages:", TARGET_PAGES)

    print_results("DENSE TOP 20", dense_results)
    print_results("BM25 TOP 20", sparse_results)
    print_results("HYBRID TOP 5", hybrid_results)

finally:
    vector_store.close()
