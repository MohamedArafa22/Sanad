
class ContentFormatter:
    """
    Converts structured Knowledge Base blocks into
    searchable text for Dense and Sparse retrieval.

    Preserves original structured content separately.
    Supports Arabic and English.
    """

    def format_block(self, block: dict) -> dict:
        content_type = block["content_type"]
        content_data = block["content_data"]

        formatters = {
            "paragraph": self._format_paragraph,
            "table": self._format_table,
            "list": self._format_list,
            "procedure": self._format_procedure,
            "faq": self._format_faq
        }

        formatter = formatters.get(content_type)

        if formatter is None:
            raise ValueError(
                f"Unsupported content type: {content_type}"
            )

        formatted_content = formatter(content_data)

        if not formatted_content.strip():
            raise ValueError(
                f"Empty formatted content for block "
                f"{block['block_id']}"
            )

        return {
            **block,
            "content": formatted_content
        }

    def format_blocks(self, blocks: list[dict]) -> list[dict]:
        return [
            self.format_block(block)
            for block in blocks
        ]

    @staticmethod
    def _format_paragraph(data: dict) -> str:
        return data["text"].strip()

    @staticmethod
    def _format_table(data: dict) -> str:
        title = data.get("title")
        columns = data.get("columns", [])
        rows = data.get("rows", [])

        parts = []

        if title:
            parts.append(f"Table: {title}")

        for row_index, row in enumerate(rows, start=1):
            cells = row.get("cells", [])
            row_id = row.get("row_id")

            row_parts = []

            for column, value in zip(columns, cells):
                row_parts.append(
                    f"{column}: {value}"
                )

            # Preserve extra cells if columns are incomplete.
            if len(cells) > len(columns):
                for index, value in enumerate(
                    cells[len(columns):],
                    start=len(columns) + 1
                ):
                    row_parts.append(
                        f"Field {index}: {value}"
                    )

            if row_id:
                parts.append(f"Row ID: {row_id}")

            parts.extend(row_parts)

            if row_index < len(rows):
                parts.append("")

        return "\n".join(parts).strip()

    @staticmethod
    def _format_list(data: dict) -> str:
        items = data.get("items", [])

        return "\n".join(
            f"- {item}"
            for item in items
        )

    @staticmethod
    def _format_procedure(data: dict) -> str:
        title = data.get("title")
        steps = data.get("steps", [])

        parts = []

        if title:
            parts.append(f"Procedure: {title}")

        parts.extend(
            f"Step {index}: {step}"
            for index, step in enumerate(steps, start=1)
        )

        return "\n".join(parts)

    @staticmethod
    def _format_faq(data: dict) -> str:
        question = data["question"].strip()
        answer = data["answer"].strip()

        return (
            f"Question: {question}\n"
            f"Answer: {answer}"
        )
