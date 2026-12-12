
from app.retrieval.bm25_retriever import BM25Retriever
from app.retrieval.vector_store import VectorStore
from app.knowledge_base.embedding_service import EmbeddingService


class HybridRetriever:
    """
    Combines Dense and Sparse retrieval using RRF.
    """

    RRF_K = 60

    def __init__(
        self,
        vector_store: VectorStore,
        embedding_service: EmbeddingService,
        bm25_retriever: BM25Retriever
    ):
        self.vector_store = vector_store
        self.embedding_service = embedding_service
        self.bm25_retriever = bm25_retriever

    def build_index(self, documents: list[dict]):
        return self.bm25_retriever.build_index(documents)

    def search(
        self,
        query: str,
        limit: int = 5,
        candidate_limit: int = 10
    ) -> list[dict]:

        if not query or not query.strip():
            return []

        if limit <= 0 or candidate_limit <= 0:
            raise ValueError("Limits must be greater than zero.")

        # 1. Dense Retrieval
        query_embedding = self.embedding_service.embed_query(query)

        dense_results = self.vector_store.search(
            query_embedding=query_embedding,
            limit=candidate_limit
        )

        # 2. Sparse Retrieval
        sparse_results = self.bm25_retriever.search(
            query=query,
            limit=candidate_limit
        )

        # 3. RRF Fusion
        fused_results = {}

        for rank, result in enumerate(dense_results, start=1):
            doc_id = str(result["id"])

            if doc_id not in fused_results:
                fused_results[doc_id] = {
                    **result,
                    "dense_score": result["score"],
                    "sparse_score": None,
                    "dense_rank": rank,
                    "sparse_rank": None,
                    "rrf_score": 0.0
                }

            fused_results[doc_id]["rrf_score"] += (
                1 / (self.RRF_K + rank)
            )

        for rank, result in enumerate(sparse_results, start=1):
            doc_id = str(result["id"])

            if doc_id not in fused_results:
                fused_results[doc_id] = {
                    **result,
                    "dense_score": None,
                    "sparse_score": result["score"],
                    "dense_rank": None,
                    "sparse_rank": rank,
                    "rrf_score": 0.0
                }
            else:
                fused_results[doc_id]["sparse_score"] = result["score"]
                fused_results[doc_id]["sparse_rank"] = rank

            fused_results[doc_id]["rrf_score"] += (
                1 / (self.RRF_K + rank)
            )

        # 4. Sort by RRF score
        results = sorted(
            fused_results.values(),
            key=lambda item: item["rrf_score"],
            reverse=True
        )

        return results[:limit]
