
import math


class RetrievalEvaluator:
    """
    Evaluates retrieval results using page-level relevance.

    Metrics:
    - Recall@K
    - MRR@K
    - nDCG@K
    """

    @staticmethod
    def _unique_pages(results):
        """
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

    @staticmethod
    def _is_relevant(result, relevant_pages):
        page_key = (
            result["source"],
            result["page_number"]
        )

        return page_key in relevant_pages

    def evaluate_query(
        self,
        results: list[dict],
        relevant_pages: set,
        k: int = 5
    ) -> dict:

        if not relevant_pages:
            raise ValueError(
                "Ground truth cannot be empty."
            )

        if k <= 0:
            raise ValueError(
                "K must be greater than zero."
            )

        ranked_results = self._unique_pages(results)[:k]

        relevance = [
            int(
                self._is_relevant(result, relevant_pages)
            )
            for result in ranked_results
        ]

        # Recall@K
        retrieved_relevant = sum(relevance)

        recall = (
            retrieved_relevant / len(relevant_pages)
        )

        # MRR@K
        reciprocal_rank = 0.0

        for rank, is_relevant in enumerate(
            relevance,
            start=1
        ):
            if is_relevant:
                reciprocal_rank = 1 / rank
                break

        # nDCG@K
        dcg = sum(
            rel / math.log2(rank + 1)
            for rank, rel in enumerate(
                relevance,
                start=1
            )
        )

        ideal_relevance = [
            1
        ] * min(len(relevant_pages), k)

        idcg = sum(
            rel / math.log2(rank + 1)
            for rank, rel in enumerate(
                ideal_relevance,
                start=1
            )
        )

        ndcg = dcg / idcg if idcg > 0 else 0.0

        return {
            "recall": recall,
            "mrr": reciprocal_rank,
            "ndcg": ndcg
        }
