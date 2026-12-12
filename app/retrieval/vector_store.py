
from uuid import uuid5, NAMESPACE_URL

from qdrant_client import QdrantClient, models


class VectorStore:
    """
    Handles vector storage and retrieval using Qdrant.

    Supports:
    - Existing PDF chunks.
    - Structured JSON chunks.
    - Metadata preservation.
    """

    COLLECTION_NAME = "kemet_market_knowledge"
    VECTOR_SIZE = 1024

    def __init__(
        self,
        host: str = "localhost",
        port: int = 6333
    ):
        self.client = QdrantClient(
            host=host,
            port=port
        )

    # =========================================================
    # 1. COLLECTION MANAGEMENT
    # =========================================================

    def create_collection(self):

        collections = self.client.get_collections().collections

        collection_exists = any(
            collection.name == self.COLLECTION_NAME
            for collection in collections
        )

        if collection_exists:
            return

        self.client.create_collection(
            collection_name=self.COLLECTION_NAME,
            vectors_config=models.VectorParams(
                size=self.VECTOR_SIZE,
                distance=models.Distance.COSINE
            )
        )

    def collection_exists(self) -> bool:

        collections = self.client.get_collections().collections

        return any(
            collection.name == self.COLLECTION_NAME
            for collection in collections
        )

    # =========================================================
    # 2. POINT ID GENERATION
    # =========================================================

    @staticmethod
    def _get_point_id(chunk: dict) -> str:
        """
        Use an existing deterministic ID when available.

        JSON chunks already contain a stable ID.

        PDF chunks retain the original ID generation
        to preserve backward compatibility.
        """

        if chunk.get("id"):
            return str(chunk["id"])

        return str(
            uuid5(
                NAMESPACE_URL,
                (
                    f"{chunk['source']}:"
                    f"{chunk['page_number']}:"
                    f"{chunk['chunk_index']}"
                )
            )
        )

    # =========================================================
    # 3. UPSERT CHUNKS
    # =========================================================

    def upsert_chunks(
        self,
        chunks: list[dict],
        embeddings
    ):

        if len(chunks) != len(embeddings):
            raise ValueError(
                "Number of chunks must match number of embeddings."
            )

        if not chunks:
            return 0

        self.create_collection()

        points = []

        for chunk, embedding in zip(chunks, embeddings):

            if len(embedding) != self.VECTOR_SIZE:
                raise ValueError(
                    f"Expected embedding size {self.VECTOR_SIZE}, "
                    f"received {len(embedding)}."
                )

            point_id = self._get_point_id(chunk)

            # Preserve all chunk metadata.
            # Qdrant supports nested JSON payload values.
            payload = {
                key: value
                for key, value in chunk.items()
                if key != "id"
            }

            points.append(
                models.PointStruct(
                    id=point_id,
                    vector=(
                        embedding.tolist()
                        if hasattr(embedding, "tolist")
                        else list(embedding)
                    ),
                    payload=payload
                )
            )

        self.client.upsert(
            collection_name=self.COLLECTION_NAME,
            points=points,
            wait=True
        )

        return len(points)

    # =========================================================
    # 4. VECTOR SEARCH
    # =========================================================

    def search(
        self,
        query_embedding,
        limit: int = 5,
        score_threshold: float | None = None
    ) -> list[dict]:

        if not self.collection_exists():
            raise RuntimeError(
                "Knowledge Base collection does not exist."
            )

        if limit <= 0:
            raise ValueError(
                "Limit must be greater than zero."
            )

        if len(query_embedding) != self.VECTOR_SIZE:
            raise ValueError(
                f"Expected embedding size {self.VECTOR_SIZE}, "
                f"received {len(query_embedding)}."
            )

        if hasattr(query_embedding, "tolist"):
            query_embedding = query_embedding.tolist()

        response = self.client.query_points(
            collection_name=self.COLLECTION_NAME,
            query=query_embedding,
            limit=limit,
            score_threshold=score_threshold,
            with_payload=True
        )

        results = []

        for point in response.points:

            payload = point.payload or {}

            results.append({
                "id": point.id,
                **payload,
                "score": point.score
            })

        return results

    # =========================================================
    # 5. GET ALL INDEXED CHUNKS
    # =========================================================

    def get_all_chunks(self) -> list[dict]:
        """
        Retrieves all indexed chunks from Qdrant.

        Returns all available metadata, including
        structured JSON metadata.
        """

        if not self.collection_exists():
            raise RuntimeError(
                "Knowledge Base collection does not exist."
            )

        all_chunks = []
        offset = None

        while True:

            response = self.client.scroll(
                collection_name=self.COLLECTION_NAME,
                limit=100,
                offset=offset,
                with_payload=True,
                with_vectors=False
            )

            points, next_offset = response

            for point in points:

                payload = point.payload or {}

                all_chunks.append({
                    "id": point.id,
                    **payload
                })

            if next_offset is None:
                break

            offset = next_offset

        return all_chunks

    # =========================================================
    # 6. COLLECTION INFORMATION
    # =========================================================

    def get_collection_info(self):

        if not self.collection_exists():
            return None

        return self.client.get_collection(
            collection_name=self.COLLECTION_NAME
        )

    # =========================================================
    # 7. CLOSE CONNECTION
    # =========================================================

    def close(self):
        self.client.close()
