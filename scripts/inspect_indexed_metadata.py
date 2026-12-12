
from collections import Counter

from app.retrieval.vector_store import VectorStore


def main():
    vector_store = VectorStore()

    try:
        chunks = vector_store.get_all_chunks()

        print("=" * 75)
        print("INDEXED METADATA INSPECTION")
        print("=" * 75)

        print(f"\nTotal chunks: {len(chunks)}")

        content_types = Counter(
            chunk.get("content_type", "pdf")
            for chunk in chunks
        )

        print("\nContent types:")
        for content_type, count in content_types.items():
            print(f"  {content_type}: {count}")

        json_chunks = [
            chunk for chunk in chunks
            if chunk.get("content_type") in {
                "paragraph", "table", "list", "procedure", "faq"
            }
        ]

        pdf_chunks = [
            chunk for chunk in chunks
            if chunk not in json_chunks
        ]

        print(f"\nPDF chunks: {len(pdf_chunks)}")
        print(f"JSON chunks: {len(json_chunks)}")

        print("\n" + "=" * 75)
        print("JSON CHUNK METADATA EXAMPLES")
        print("=" * 75)

        for chunk in json_chunks[:5]:
            print("\n" + "-" * 60)

            for field in [
                "id",
                "content_type",
                "document_id",
                "source",
                "source_page",
                "page_number",
                "section",
                "section_id",
                "row_id",
                "language"
            ]:
                print(f"{field}: {chunk.get(field)}")

            print(
                "Content:",
                str(chunk.get("content", ""))[:250]
            )

        print("\n" + "=" * 75)
        print("PDF CHUNK METADATA EXAMPLE")
        print("=" * 75)

        if pdf_chunks:
            chunk = pdf_chunks[0]

            for field in [
                "id",
                "source",
                "page_number",
                "language",
                "content_type",
                "document_id"
            ]:
                print(f"{field}: {chunk.get(field)}")

        print("\n" + "=" * 75)
        print("JSON DOCUMENT DISTRIBUTION")
        print("=" * 75)

        document_counts = Counter(
            chunk.get("document_id", "UNKNOWN")
            for chunk in json_chunks
        )

        for document_id, count in sorted(document_counts.items()):
            print(f"{document_id}: {count}")

    finally:
        vector_store.close()


if __name__ == "__main__":
    main()
