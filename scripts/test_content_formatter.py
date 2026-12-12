
from collections import Counter

from app.knowledge_base.json_document_loader import JSONDocumentLoader
from app.knowledge_base.content_formatter import ContentFormatter


def main():
    loader = JSONDocumentLoader()
    formatter = ContentFormatter()

    blocks = loader.load_directory(
        "data/knowledge_base/structured"
    )

    formatted_blocks = formatter.format_blocks(blocks)

    print("=" * 60)
    print("CONTENT FORMATTER TEST")
    print("=" * 60)

    print(f"Original blocks: {len(blocks)}")
    print(f"Formatted blocks: {len(formatted_blocks)}")

    print("\nContent types:")

    counts = Counter(
        block["content_type"]
        for block in formatted_blocks
    )

    for content_type, count in counts.items():
        print(f"  {content_type}: {count}")

    print("\nFormatted examples:")

    for content_type in (
        "table",
        "list",
        "procedure",
        "faq"
    ):
        example = next(
            block
            for block in formatted_blocks
            if block["content_type"] == content_type
        )

        print(f"\n{'=' * 60}")
        print(f"TYPE: {content_type}")
        print(f"BLOCK ID: {example['block_id']}")
        print(f"SOURCE PAGE: {example['source_page']}")
        print("-" * 60)
        print(example["content"][:1500])

    # Verify metadata preservation.
    for original, formatted in zip(
        blocks,
        formatted_blocks
    ):
        assert original["block_id"] == formatted["block_id"]
        assert original["document_id"] == formatted["document_id"]
        assert original["section_id"] == formatted["section_id"]
        assert original["source_page"] == formatted["source_page"]
        assert original["content_data"] == formatted["content_data"]
        assert formatted["content"].strip()

    print("\n" + "=" * 60)
    print("TEST PASSED")
    print("=" * 60)


if __name__ == "__main__":
    main()
