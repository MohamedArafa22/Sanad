
class ContextBuilder:
    """
    Builds a structured context from retrieved knowledge chunks.
    """

    def __init__(self, max_context_chunks: int = 5):
        if max_context_chunks <= 0:
            raise ValueError(
                "max_context_chunks must be greater than zero."
            )

        self.max_context_chunks = max_context_chunks

    def build(self, retrieved_chunks: list[dict]) -> dict:
        """
        Converts retrieved chunks into an LLM-ready context.
        """

        if not retrieved_chunks:
            return {
                "context": "",
                "sources": []
            }

        selected_chunks = retrieved_chunks[
            :self.max_context_chunks
        ]

        context_parts = []
        sources = []

        for index, chunk in enumerate(selected_chunks, start=1):
            source = chunk["source"]
            page_number = int(chunk["page_number"])
            content = chunk["content"]

            context_parts.append(
                f"""
[Source {index}]
Document: {source}
Page: {page_number}

Content:
{content}
""".strip()
            )

            sources.append({
                "source_id": index,
                "source": source,
                "page_number": page_number
            })

        context = "\n\n".join(context_parts)

        return {
            "context": context,
            "sources": sources
        }
