
import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent)
)

from app.knowledge_base.json_document_loader import JSONDocumentLoader
from app.knowledge_base.content_formatter import ContentFormatter
from app.knowledge_base.chunker import TextChunker
from app.retrieval.vector_store import VectorStore


BASE_DIR = Path(__file__).resolve().parent.parent

STRUCTURED_JSON_DIR = (
    BASE_DIR
    / "data"
    / "knowledge_base"
    / "structured"
)


def get_json_ids():

    loader = JSONDocumentLoader()

    blocks = loader.load_directory(
        str(STRUCTURED_JSON_DIR)
    )

    formatter = ContentFormatter()

    formatted_blocks = formatter.format_blocks(
        blocks
    )

    chunker = TextChunker()

    chunks = chunker.chunk_structured_blocks(
        formatted_blocks
    )

    return {
        str(chunk["id"])
        for chunk in chunks
        if chunk.get("id")
    }


def main():

    print("=" * 65)
    print("SANAD - PDF POINTS CLEANUP")
    print("=" * 65)

    json_ids = get_json_ids()

    if len(json_ids) != 598:
        raise RuntimeError(
            f"Expected 598 JSON IDs, found {len(json_ids)}. "
            "Cleanup aborted."
        )

    vector_store = VectorStore()

    try:

        all_points = vector_store.get_all_chunks()

        pdf_ids = []

        for point in all_points:

            point_id = str(point["id"])
            source = str(point.get("source", ""))

            if (
                source.lower().endswith(".pdf")
                and point_id not in json_ids
            ):
                pdf_ids.append(point["id"])

        if len(all_points) != 1018:
            raise RuntimeError(
                f"Expected 1018 points, found {len(all_points)}. "
                "Cleanup aborted. Re-inspect the collection."
            )

        if len(pdf_ids) != 420:
            raise RuntimeError(
                f"Expected 420 PDF points, found {len(pdf_ids)}. "
                "Cleanup aborted."
            )

        print(f"\nJSON IDs protected: {len(json_ids)}")
        print(f"PDF points identified: {len(pdf_ids)}")

        print("\nDeleting PDF points only...")

        vector_store.client.delete(
            collection_name=vector_store.COLLECTION_NAME,
            points_selector=models.PointIdsList(
                points=pdf_ids
            ),
            wait=True
        )

        remaining_points = vector_store.get_all_chunks()

        remaining_ids = {
            str(point["id"])
            for point in remaining_points
        }

        remaining_json = remaining_ids.intersection(
            json_ids
        )

        print("\n" + "=" * 65)
        print("CLEANUP RESULTS")
        print("=" * 65)

        print(f"Remaining Qdrant points: {len(remaining_points)}")
        print(f"Remaining JSON points: {len(remaining_json)}")
        print(
            f"Remaining non-JSON points: "
            f"{len(remaining_ids - json_ids)}"
        )

        if (
            len(remaining_points) != 598
            or len(remaining_json) != 598
            or len(remaining_ids - json_ids) != 0
        ):
            raise RuntimeError(
                "Post-cleanup verification failed. "
                "Inspect Qdrant before continuing."
            )

        print("\nJSON-only cleanup completed successfully!")

    finally:
        vector_store.close()


if __name__ == "__main__":
    from qdrant_client import models
    main()
