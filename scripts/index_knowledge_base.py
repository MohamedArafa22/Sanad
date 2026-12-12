
import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent)
)

from app.knowledge_base.json_document_loader import JSONDocumentLoader
from app.knowledge_base.content_formatter import ContentFormatter
from app.knowledge_base.chunker import TextChunker
from app.knowledge_base.embedding_service import EmbeddingService
from app.retrieval.vector_store import VectorStore


BASE_DIR = Path(__file__).resolve().parent.parent

STRUCTURED_JSON_DIR = (
    BASE_DIR
    / "data"
    / "knowledge_base"
    / "structured"
)


def load_json_chunks(chunker):
    """Load, format and chunk structured JSON documents."""

    print("\n[1/4] Loading structured JSON documents...")

    if not STRUCTURED_JSON_DIR.exists():
        raise FileNotFoundError(
            f"JSON directory not found: {STRUCTURED_JSON_DIR}"
        )

    json_loader = JSONDocumentLoader()

    blocks = json_loader.load_directory(
        str(STRUCTURED_JSON_DIR)
    )

    if not blocks:
        raise ValueError(
            "No structured JSON blocks were loaded."
        )

    print(f"Blocks loaded: {len(blocks)}")

    formatter = ContentFormatter()

    formatted_blocks = formatter.format_blocks(
        blocks
    )

    print(
        f"Blocks formatted: {len(formatted_blocks)}"
    )

    print("\n[2/4] Creating structured JSON chunks...")

    json_chunks = chunker.chunk_structured_blocks(
        formatted_blocks
    )

    if not json_chunks:
        raise ValueError(
            "No JSON chunks were generated."
        )

    print(
        f"JSON chunks created: {len(json_chunks)}"
    )

    return json_chunks


def validate_chunks(chunks):
    """Validate JSON chunks and their deterministic IDs."""

    print("\nValidating JSON chunks...")

    required_fields = [
        "id",
        "content",
        "source",
        "page_number",
        "chunk_index",
        "language"
    ]

    effective_ids = set()

    for index, chunk in enumerate(chunks):

        for field in required_fields:

            if field not in chunk:
                raise ValueError(
                    f"JSON chunk #{index} missing field: {field}"
                )

        if not isinstance(chunk["content"], str):
            raise TypeError(
                f"JSON chunk #{index} content must be a string."
            )

        if not chunk["content"].strip():
            raise ValueError(
                f"JSON chunk #{index} has empty content."
            )

        if not chunk["id"]:
            raise ValueError(
                f"JSON chunk #{index} has no deterministic ID."
            )

        effective_id = str(chunk["id"])

        if effective_id in effective_ids:
            raise ValueError(
                f"Duplicate JSON chunk ID detected: {effective_id}"
            )

        effective_ids.add(effective_id)

    print("JSON chunk validation passed.")

    return chunks


def main():

    print("=" * 65)
    print("SANAD - JSON ONLY KNOWLEDGE BASE INDEXING")
    print("=" * 65)

    chunker = TextChunker()

    # 1. Load and chunk JSON only.
    json_chunks = load_json_chunks(
        chunker
    )

    # 2. Validate JSON chunks.
    json_chunks = validate_chunks(
        json_chunks
    )

    print("\nINDEXING SUMMARY")
    print("-" * 65)
    print(f"Source: Structured JSON only")
    print(f"JSON chunks: {len(json_chunks)}")

    # 3. Generate embeddings.
    print("\n[3/4] Generating embeddings...")

    embedding_service = EmbeddingService(
        device="cpu"
    )

    texts = [
        chunk["content"]
        for chunk in json_chunks
    ]

    embeddings = embedding_service.embed_texts(
        texts,
        batch_size=8
    )

    print(
        f"Embeddings shape: {embeddings.shape}"
    )

    if len(embeddings) != len(json_chunks):
        raise ValueError(
            "Embedding count does not match JSON chunk count."
        )

    # 4. Upsert into existing Qdrant collection.
    print("\n[4/4] Storing JSON vectors in Qdrant...")

    vector_store = VectorStore()

    try:

        before_info = vector_store.get_collection_info()

        before_count = (
            before_info.points_count
            if before_info is not None
            else 0
        )

        print(
            f"Points before indexing: {before_count}"
        )

        stored_count = vector_store.upsert_chunks(
            chunks=json_chunks,
            embeddings=embeddings
        )

        after_info = vector_store.get_collection_info()

        print("\n" + "=" * 65)
        print("JSON INDEXING RESULTS")
        print("=" * 65)

        print(f"JSON chunks processed: {len(json_chunks)}")
        print(f"Vectors upserted: {stored_count}")

        print(f"Points before: {before_count}")
        print(f"Points after: {after_info.points_count}")

        print(
            f"Collection: {vector_store.COLLECTION_NAME}"
        )

        print(
            f"Collection status: {after_info.status}"
        )

        print(
            "\nJSON Knowledge Base indexing completed successfully!"
        )

    finally:

        vector_store.close()


if __name__ == "__main__":
    main()
