
from collections import defaultdict

from app.retrieval.vector_store import VectorStore


def main():
    vector_store = VectorStore()

    try:
        chunks = vector_store.get_all_chunks()

        grouped = defaultdict(list)

        for chunk in chunks:
            key = (
                chunk.get("source"),
                chunk.get("page_number")
            )

            grouped[key].append(chunk)

        print("=" * 90)
        print("DUPLICATE CHUNK INSPECTION")
        print("=" * 90)

        duplicate_groups = 0

        for (source, page), page_chunks in grouped.items():

            contents = defaultdict(list)

            for chunk in page_chunks:
                content = str(
                    chunk.get("content", "")
                ).strip()

                normalized = " ".join(
                    content.split()
                )

                contents[normalized].append(chunk)

            duplicates = {
                content: items
                for content, items in contents.items()
                if len(items) > 1
            }

            if not duplicates:
                continue

            duplicate_groups += 1

            print("\n" + "-" * 90)
            print(f"Source: {source}")
            print(f"Page: {page}")
            print(f"Total chunks: {len(page_chunks)}")

            for content, items in duplicates.items():

                print(f"\nRepeated count: {len(items)}")

                for item in items:
                    print(
                        f"ID: {item.get('id')} | "
                        f"Type: {item.get('content_type')} | "
                        f"Document ID: {item.get('document_id')}"
                    )

                print(f"Content: {content[:500]}")

        print("\n" + "=" * 90)
        print(f"Duplicate groups found: {duplicate_groups}")
        print("=" * 90)

    finally:
        vector_store.close()


if __name__ == "__main__":
    main()
