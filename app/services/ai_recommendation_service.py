
from sqlalchemy.orm import Session

from app.database.models import Ticket, AIRecommendation
from app.knowledge_base.embedding_service import EmbeddingService
from app.retrieval.vector_store import VectorStore
from app.retrieval.bm25_retriever import BM25Retriever
from app.retrieval.hybrid_retriever import HybridRetriever
from app.retrieval.context_builder import ContextBuilder
from app.services.llm_provider import LLMProvider
from app.services.response_generation_service import (
    ResponseGenerationService
)


class AIRecommendationService:

    def __init__(self, llm_provider: LLMProvider):

        self.vector_store = VectorStore()

        embedding_service = EmbeddingService(
            device="cpu"
        )

        self.bm25_retriever = BM25Retriever()

        self.hybrid_retriever = HybridRetriever(
            vector_store=self.vector_store,
            embedding_service=embedding_service,
            bm25_retriever=self.bm25_retriever
        )

        self.context_builder = ContextBuilder(
            max_context_chunks=5
        )

        self.response_service = ResponseGenerationService(
            llm_provider=llm_provider
        )

        # Load and index the Knowledge Base once.
        chunks = self.vector_store.get_all_chunks()

        if not chunks:
            raise RuntimeError(
                "Knowledge Base is empty."
            )

        self.hybrid_retriever.build_index(chunks)

        print(
            f"AI Recommendation Service initialized "
            f"with {len(chunks)} KB chunks."
        )

    def generate_recommendation(
        self,
        db: Session,
        ticket_id: int
    ):

        ticket = db.query(Ticket).filter(
            Ticket.id == ticket_id
        ).first()

        if ticket is None:
            raise LookupError("Ticket not found")

        # Use redacted content whenever available.
        subject = (
            ticket.redacted_subject
            or ticket.subject
        )

        description = (
            ticket.redacted_description
            or ticket.description
        )

        question_parts = [
            f"Ticket Subject: {subject}",
            f"Customer Issue: {description}"
        ]

        if ticket.category:
            question_parts.append(
                f"Category: {ticket.category}"
            )

        if ticket.priority:
            question_parts.append(
                f"Priority: {ticket.priority}"
            )

        if ticket.department:
            question_parts.append(
                f"Department: {ticket.department}"
            )

        if ticket.language:
            question_parts.append(
                f"Language: {ticket.language}"
            )

        question = "\n".join(question_parts)

        # 1. Hybrid Retrieval
        retrieved_chunks = self.hybrid_retriever.search(
            query=question,
            limit=5,
            candidate_limit=10
        )

        if not retrieved_chunks:
            raise ValueError(
                "No relevant Knowledge Base content found."
            )

        # 2. Context Building
        rag_data = self.context_builder.build(
            retrieved_chunks
        )

        if not rag_data["context"] or not rag_data["sources"]:
            raise ValueError(
                "Failed to build Knowledge Base context."
            )

        # 3. Generate grounded response
        draft_response = self.response_service.generate_response(
            question=question,
            context=rag_data["context"],
            sources=rag_data["sources"]
        )

        # 4. Save recommendation as pending.
        recommendation = AIRecommendation(
            ticket_id=ticket.id,
            draft_response=draft_response,
            rationale="Generated using Kemet Market Knowledge Base.",
            suggested_action=None,
            action_payload=None,
            citations=rag_data["sources"],
            status="pending"
        )

        try:
            db.add(recommendation)
            db.commit()
            db.refresh(recommendation)

            return recommendation

        except Exception:
            db.rollback()
            raise
