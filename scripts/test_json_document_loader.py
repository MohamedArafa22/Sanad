
from collections import Counter

from app.knowledge_base.json_document_loader import JSONDocumentLoader


def main():
    loader = JSONDocumentLoader()

    blocks = loader.load_directory(
        "data/knowledge_base/structured"
    )

    print("=" * 60)
    print("JSON DOCUMENT LOADER TEST")
    print("=" * 60)

    print(f"Total blocks loaded: {len(blocks)}")

    print("\nContent types:")
    for content_type, count in Counter(
        block["content_type"] for block in blocks
    ).items():
        print(f"  {content_type}: {count}")

    print("\nLanguages:")
    for language, count in Counter(
        block["language"] for block in blocks
    ).items():
        print(f"  {language}: {count}")

    print("\nDocuments:")
    for document_id in sorted({
        block["document_id"] for block in blocks
    }):
        document_blocks = [
            block for block in blocks
            if block["document_id"] == document_id
        ]

        print(
            f"  {document_id}: {len(document_blocks)} blocks"
        )

    print("\nFirst loaded block:")
    first_block = blocks[0]

    for key, value in first_block.items():
        print(f"{key}: {value}")

    print("\n" + "=" * 60)
    print("TEST PASSED")
    print("=" * 60)


if __name__ == "__main__":
    main()

