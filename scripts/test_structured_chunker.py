
from collections import Counter

from app.knowledge_base.json_document_loader import JSONDocumentLoader
from app.knowledge_base.content_formatter import ContentFormatter
from app.knowledge_base.chunker import TextChunker


def main():

    print("=" * 60)
    print("STRUCTURED CHUNKER TEST")
    print("=" * 60)

    # 1. Load JSON blocks
    loader = JSONDocumentLoader()

    blocks = loader.load_directory(
        "data/knowledge_base/structured"
    )

    print(f"\nLoaded blocks: {len(blocks)}")

    # 2. Format blocks
    formatter = ContentFormatter()

    formatted_blocks = formatter.format_blocks(blocks)

    # 3. Chunk structured blocks
    chunker = TextChunker(
        chunk_size=1000,
        chunk_overlap=150
    )

    chunks = chunker.chunk_structured_blocks(
        formatted_blocks
    )

    print(f"Generated chunks: {len(chunks)}")

    # 4. Count chunk types
    type_counts = Counter(
        chunk["content_type"]
        for chunk in chunks
    )

    print("\nChunk types:")

    for content_type, count in sorted(type_counts.items()):
        print(f"  {content_type}: {count}")

    # 5. Validate metadata
    required_fields = [
        "id",
        "document_id",
        "block_id",
        "section_id",
        "source",
        "page_number",
        "chunk_index",
        "language",
        "content",
        "content_type"
    ]

    ids = set()

    for chunk in chunks:

        for field in required_fields:
            assert field in chunk, (
                f"Missing field: {field}"
            )

        assert chunk["content"].strip()
        assert chunk["id"] not in ids, "Duplicate chunk ID"

        ids.add(chunk["id"])

    # 6. Validate table row context
    table_chunks = [
        chunk for chunk in chunks
        if chunk["content_type"] == "table"
    ]

    for chunk in table_chunks:
        assert "Row ID:" in chunk["content"], (
            "Table chunk is missing Row ID"
        )

    # 7. Validate deterministic IDs
    repeated_chunks = chunker.chunk_structured_blocks(
        formatted_blocks
    )

    assert [
        chunk["id"] for chunk in chunks
    ] == [
        chunk["id"] for chunk in repeated_chunks
    ], "Chunk IDs are not deterministic"

    # 8. Display examples
    print("\nExample chunks:")

    for content_type in ["paragraph", "table", "faq"]:

        example = next(
            (
                chunk for chunk in chunks
                if chunk["content_type"] == content_type
            ),
            None
        )

        if example:
            print("\n" + "=" * 60)
            print(f"TYPE: {content_type}")
            print(f"CHUNK ID: {example['id']}")
            print(f"BLOCK ID: {example['block_id']}")
            print(f"SOURCE PAGE: {example['page_number']}")
            print("-" * 60)
            print(example["content"][:1000])

    print("\n" + "=" * 60)
    print("TEST PASSED")
    print("=" * 60)


if __name__ == "__main__":
    main()
