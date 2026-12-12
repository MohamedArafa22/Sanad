
import sys
import json
from pathlib import Path
from collections import defaultdict

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent)
)

from app.knowledge_base.embedding_service import EmbeddingService
from app.retrieval.vector_store import VectorStore
from app.retrieval.bm25_retriever import BM25Retriever
from app.retrieval.hybrid_retriever import HybridRetriever
from app.retrieval.evaluation import RetrievalEvaluator


GROUND_TRUTH_PATH = Path(
    "data/evaluation/ground_truth.json"
)

TOP_K = 5
CANDIDATE_LIMIT = 20

# Print diagnostics for Hybrid queries below this recall.
DIAGNOSTIC_RECALL_THRESHOLD = 1.0


def load_ground_truth():
    with open(
        GROUND_TRUTH_PATH,
        "r",
        encoding="utf-8"
    ) as file:
        return json.load(file)["queries"]


def get_relevant_pages(query_data):
    relevant_pages = set()

    for item in query_data["relevant_pages"]:
        source = item["source"]

        for page in item["pages"]:
            relevant_pages.add((source, page))

    return relevant_pages


def get_unique_pages(results):
    """
    Same page-level deduplication logic used by RetrievalEvaluator.
    Keeps the first occurrence of each source/page pair.
    """

    unique_results = []
    seen_pages = set()

    for result in results:
        page_key = (
            result["source"],
            result["page_number"]
        )

        if page_key in seen_pages:
            continue

        seen_pages.add(page_key)
        unique_results.append(result)

    return unique_results


def print_metrics(metrics):
    print(
        f"Recall@{TOP_K}: {metrics['recall']:.4f}"
    )
    print(
        f"MRR@{TOP_K}:    {metrics['mrr']:.4f}"
    )
    print(
        f"nDCG@{TOP_K}:   {metrics['ndcg']:.4f}"
    )


def print_hybrid_diagnostics(
    query_id,
    relevant_pages,
    hybrid_results
):
    """
    Shows retrieved and missing relevant pages for Hybrid.
    """

    ranked_results = get_unique_pages(
        hybrid_results
    )[:TOP_K]

    retrieved_pages = {
        (
            result["source"],
            result["page_number"]
        )
        for result in ranked_results
    }

    found_pages = relevant_pages & retrieved_pages
    missing_pages = relevant_pages - retrieved_pages

    print("\n" + "-" * 75)
    print(f"HYBRID DIAGNOSTICS: {query_id}")
    print("-" * 75)

    print("\nRetrieved pages:")

    for rank, result in enumerate(
        ranked_results,
        start=1
    ):
        source = result["source"]
        page = result["page_number"]

        status = (
            "RELEVANT"
            if (source, page) in relevant_pages
            else "NOT RELEVANT"
        )

        print(
            f"{rank}. [{status}] "
            f"{source} | Page {page}"
        )

        # Print score only if provided by the retriever.
        score = result.get("score")

        if score is not None:
            print(f"   Score: {score}")

    print("\nRelevant pages found:")

    if found_pages:
        for source, page in sorted(found_pages):
            print(f"  - {source} | Page {page}")
    else:
        print("  None")

    print("\nRelevant pages missing:")

    if missing_pages:
        for source, page in sorted(missing_pages):
            print(f"  - {source} | Page {page}")
    else:
        print("  None")

    print(
        f"\nCoverage: {len(found_pages)}/"
        f"{len(relevant_pages)} relevant pages"
    )


def main():
    vector_store = VectorStore()

    embedding_service = EmbeddingService(
        device="cpu"
    )

    bm25_retriever = BM25Retriever()

    evaluator = RetrievalEvaluator()

    hybrid_retriever = HybridRetriever(
        vector_store=vector_store,
        embedding_service=embedding_service,
        bm25_retriever=bm25_retriever
    )

    methods_totals = defaultdict(
        lambda: {
            "recall": 0.0,
            "mrr": 0.0,
            "ndcg": 0.0
        }
    )

    diagnostic_queries = []

    queries = load_ground_truth()

    try:
        print("Loading Knowledge Base chunks...")

        chunks = vector_store.get_all_chunks()

        hybrid_retriever.build_index(chunks)

        print(f"Loaded {len(chunks)} chunks.")
        print(f"Evaluation queries: {len(queries)}")

        for query_data in queries:
            query_id = query_data["id"]
            query = query_data["query"]

            relevant_pages = get_relevant_pages(
                query_data
            )

            print("\n" + "=" * 75)
            print(f"{query_id}: {query}")
            print("=" * 75)

            # 1. Dense Retrieval
            query_embedding = embedding_service.embed_query(
                query
            )

            dense_results = vector_store.search(
                query_embedding=query_embedding,
                limit=TOP_K
            )

            # 2. Sparse Retrieval
            sparse_results = bm25_retriever.search(
                query=query,
                limit=TOP_K
            )

            # 3. Hybrid Retrieval
            hybrid_results = hybrid_retriever.search(
                query=query,
                limit=TOP_K,
                candidate_limit=CANDIDATE_LIMIT
            )

            all_results = {
                "Dense": dense_results,
                "BM25": sparse_results,
                "Hybrid": hybrid_results
            }

            for method_name, results in all_results.items():
                metrics = evaluator.evaluate_query(
                    results=results,
                    relevant_pages=relevant_pages,
                    k=TOP_K
                )

                print(f"\n{method_name}")
                print_metrics(metrics)

                for metric_name, value in metrics.items():
                    methods_totals[method_name][metric_name] += value

                if (
                    method_name == "Hybrid"
                    and metrics["recall"] < DIAGNOSTIC_RECALL_THRESHOLD
                ):
                    diagnostic_queries.append({
                        "query_id": query_id,
                        "query": query,
                        "relevant_pages": relevant_pages,
                        "results": hybrid_results,
                        "metrics": metrics
                    })

        # Final average metrics
        print("\n\n" + "=" * 75)
        print("FINAL EVALUATION RESULTS")
        print("=" * 75)

        for method_name, totals in methods_totals.items():
            print(f"\n{method_name}")

            for metric_name, total in totals.items():
                average = total / len(queries)

                print(
                    f"{metric_name.upper()}@{TOP_K}: "
                    f"{average:.4f}"
                )

        # Diagnostic report
        print("\n\n" + "=" * 75)
        print("HYBRID RETRIEVAL DIAGNOSTIC REPORT")
        print("=" * 75)

        print(
            f"Queries requiring investigation: "
            f"{len(diagnostic_queries)}"
        )

        for item in diagnostic_queries:
            print(
                f"\n{item['query_id']} | "
                f"Recall@{TOP_K}: "
                f"{item['metrics']['recall']:.4f}"
            )

            print_hybrid_diagnostics(
                query_id=item["query_id"],
                relevant_pages=item["relevant_pages"],
                hybrid_results=item["results"]
            )

    finally:
        vector_store.close()


if __name__ == "__main__":
    main()
