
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


def get_expected_json_ids():
    """Rebuild JSON chunks and collect their expected IDs."""

    loader = JSONDocumentLoader()

    blocks = loader.load_directory(
        str(STRUCTURED_JSON_DIR)
    )

    if not blocks:
        raise ValueError("No JSON blocks found.")

    formatter = ContentFormatter()

    formatted_blocks = formatter.format_blocks(
        blocks
    )

    chunker = TextChunker()

    json_chunks = chunker.chunk_structured_blocks(
        formatted_blocks
    )

    expected_ids = {
        str(chunk["id"])
        for chunk in json_chunks
        if chunk.get("id")
    }

    if len(expected_ids) != len(json_chunks):
        raise ValueError(
            "Some JSON chunks have missing or duplicate IDs."
        )

    return expected_ids, json_chunks


def main():

    print("=" * 65)
    print("SANAD - QDRANT SOURCE INSPECTION")
    print("=" * 65)

    if not STRUCTURED_JSON_DIR.exists():
        raise FileNotFoundError(
            f"JSON directory not found: {STRUCTURED_JSON_DIR}"
        )

    expected_ids, json_chunks = get_expected_json_ids()

    print(f"\nExpected JSON chunks: {len(json_chunks)}")
    print(f"Expected unique JSON IDs: {len(expected_ids)}")

    vector_store = VectorStore()

    try:

        all_points = vector_store.get_all_chunks()

        actual_ids = {
            str(point["id"])
            for point in all_points
        }

        json_points = [
            point
            for point in all_points
            if str(point["id"]) in expected_ids
        ]

        non_json_points = [
            point
            for point in all_points
            if str(point["id"]) not in expected_ids
        ]

        missing_json_ids = expected_ids - actual_ids

        print("\n" + "=" * 65)
        print("QDRANT INSPECTION RESULTS")
        print("=" * 65)

        print(f"Total Qdrant points: {len(all_points)}")
        print(f"Matched JSON points: {len(json_points)}")
        print(f"Non-JSON points: {len(non_json_points)}")
        print(f"Missing JSON points: {len(missing_json_ids)}")

        if non_json_points:

            print("\nNON-JSON POINT SAMPLES")
            print("-" * 65)

            for point in non_json_points[:15]:

                print(f"\nID: {point['id']}")
                print(f"Source: {point.get('source')}")
                print(f"Page: {point.get('page_number')}")
                print(f"Chunk index: {point.get('chunk_index')}")
                print(f"Document ID: {point.get('document_id')}")

        if missing_json_ids:

            print("\nMISSING JSON ID SAMPLES")
            print("-" * 65)

            for point_id in list(missing_json_ids)[:10]:
                print(point_id)

        if len(json_points) == len(expected_ids):
            print("\nAll expected JSON points are present.")
        else:
            print("\nWARNING: JSON points are missing or unmatched.")

        print("\nInspection completed. No data was modified.")

    finally:
        vector_store.close()


if __name__ == "__main__":
    main()
