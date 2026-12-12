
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
from app.services.llm_provider import LLMProvider
from app.services.response_generation_service import (
    ResponseGenerationService
)


def main():
    vector_store = VectorStore()

    try:
        embedding_service = EmbeddingService(
            device="cpu"
        )

        bm25_retriever = BM25Retriever()

        hybrid_retriever = HybridRetriever(
            vector_store=vector_store,
            embedding_service=embedding_service,
            bm25_retriever=bm25_retriever
        )

        context_builder = ContextBuilder(
            max_context_chunks=5
        )

        llm_provider = LLMProvider()

        response_service = ResponseGenerationService(
            llm_provider=llm_provider
        )

        
        queries = [
             "ما مدة صلاحية رصيد Kemet Credit الناتج عن استرداد مبلغ عملية شراء؟"
        ]


        print("Loading Knowledge Base...")

        chunks = vector_store.get_all_chunks()

        hybrid_retriever.build_index(chunks)

        print(f"Loaded {len(chunks)} chunks.")

        for query in queries:
            print("\n" + "=" * 75)
            print("CUSTOMER QUESTION:")
            print(query)
            print("=" * 75)

            # 1. Hybrid Retrieval
            retrieved_chunks = hybrid_retriever.search(
                query=query,
                limit=5,
                candidate_limit=10
            )

            # 2. Context Building
            rag_data = context_builder.build(
                retrieved_chunks
            )

            # 3. Print Retrieved Sources
            print("\nRETRIEVED SOURCES:")

            for source in rag_data["sources"]:
                print(
                    f"- {source['source']} "
                    f"(Page {source['page_number']})"
                )

            # 4. Print Full Retrieved Context
            print("\n" + "=" * 75)
            print("FULL RETRIEVED CONTEXT:")
            print("=" * 75)

            print(rag_data["context"])

            print("\n" + "=" * 75)

            # 5. Response Generation + Citation Validation
            answer = response_service.generate_response(
                question=query,
                context=rag_data["context"],
                sources=rag_data["sources"]
            )

            print("\nGENERATED ANSWER:")
            print(answer)

            print("\nCITATION VALIDATION COMPLETED.")

    finally:
        vector_store.close()


if __name__ == "__main__":
    main()
