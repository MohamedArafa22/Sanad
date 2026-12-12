
import re
import uuid


class TextChunker:
    """
    Supports two independent chunking pipelines:

    1. PDF page-based chunking.
    2. Structured JSON block-based chunking.

    Preserves metadata for RAG citations.
    Supports Arabic and English.
    """

    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 150
    ):
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive.")

        if chunk_overlap < 0:
            raise ValueError("chunk_overlap cannot be negative.")

        if chunk_overlap >= chunk_size:
            raise ValueError(
                "chunk_overlap must be smaller than chunk_size."
            )

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    # =========================================================
    # 1. EXISTING PDF CHUNKING
    # =========================================================

    def chunk_documents(
        self,
        documents: list[dict]
    ) -> list[dict]:

        all_chunks = []
        chunk_counters = {}

        for document in documents:

            text = document.get("text", "").strip()

            if not text:
                continue

            source = document["source"]
            page_number = document["page_number"]

            language = self._detect_language(text)

            text_parts = self._split_into_parts(text)
            page_chunks = self._build_chunks(text_parts)

            for chunk_text in page_chunks:

                chunk_index = chunk_counters.get(source, 0)

                all_chunks.append({
                    "source": source,
                    "page_number": page_number,
                    "chunk_index": chunk_index,
                    "language": language,
                    "section": None,
                    "content": chunk_text
                })

                chunk_counters[source] = chunk_index + 1

        return all_chunks

    # =========================================================
    # 2. STRUCTURED JSON BLOCK CHUNKING
    # =========================================================

    def chunk_structured_blocks(
        self,
        blocks: list[dict]
    ) -> list[dict]:
        """
        Chunk formatted JSON blocks independently.

        Each block preserves its metadata and receives
        deterministic chunk IDs.

        Tables are chunked row by row to preserve
        column-value relationships.
        """

        all_chunks = []

        for block in blocks:

            content_type = block.get("content_type")

            if content_type == "table":
                block_chunks = self._chunk_table_block(block)

            else:
                block_chunks = self._chunk_text_block(block)

            all_chunks.extend(block_chunks)

        return all_chunks

    # =========================================================
    # 3. NORMAL STRUCTURED TEXT BLOCKS
    # =========================================================

    def _chunk_text_block(
        self,
        block: dict
    ) -> list[dict]:

        text = block.get("content", "").strip()

        if not text:
            return []

        text_parts = self._split_into_parts(text)
        content_chunks = self._build_chunks(text_parts)

        return [
            self._build_structured_chunk(
                block=block,
                content=chunk_text,
                chunk_index=index
            )
            for index, chunk_text in enumerate(content_chunks)
        ]

    # =========================================================
    # 4. TABLE BLOCK CHUNKING
    # =========================================================

    def _chunk_table_block(
        self,
        block: dict
    ) -> list[dict]:

        data = block.get("content_data", {})

        columns = data.get("columns", [])
        rows = data.get("rows", [])
        title = data.get("title")

        if not rows:
            return []

        table_chunks = []

        for row in rows:

            cells = row.get("cells", [])
            row_id = row.get("row_id", "unknown")

            formatted_row = self._format_table_row(
                columns=columns,
                cells=cells,
                row_id=row_id,
                title=title
            )

            # Keep a complete row together whenever possible.
            if len(formatted_row) <= self.chunk_size:

                table_chunks.append(formatted_row)

            else:
                # Split oversized rows while retaining
                # the row ID and column name.
                table_chunks.extend(
                    self._split_long_table_row(
                        columns=columns,
                        cells=cells,
                        row_id=row_id,
                        title=title
                    )
                )

        return [
            self._build_structured_chunk(
                block=block,
                content=chunk_text,
                chunk_index=index
            )
            for index, chunk_text in enumerate(table_chunks)
        ]

    def _format_table_row(
        self,
        columns: list,
        cells: list,
        row_id: str,
        title: str | None = None
    ) -> str:
        """Format a table row with explicit column names."""

        lines = []

        if title:
            lines.append(f"Table: {title}")

        lines.append(f"Row ID: {row_id}")

        for index, cell in enumerate(cells):

            if index < len(columns):
                column_name = columns[index]
            else:
                column_name = f"Field {index + 1}"

            lines.append(f"{column_name}: {cell}")

        return "\n".join(lines)

    def _split_long_table_row(
        self,
        columns: list,
        cells: list,
        row_id: str,
        title: str | None = None
    ) -> list[str]:
        """
        Split an oversized table row by its individual fields.

        Every resulting piece retains its row ID and
        corresponding column name.
        """

        pieces = []

        for index, cell in enumerate(cells):

            if index < len(columns):
                column_name = columns[index]
            else:
                column_name = f"Field {index + 1}"

            value = str(cell).strip()

            prefix_lines = []

            if title:
                prefix_lines.append(f"Table: {title}")

            prefix_lines.append(f"Row ID: {row_id}")
            prefix_lines.append(f"{column_name}:")

            prefix = "\n".join(prefix_lines)

            available_size = self.chunk_size - len(prefix) - 1

            if available_size <= 0:
                raise ValueError(
                    "chunk_size is too small for table metadata."
                )

            if len(prefix) + 1 + len(value) <= self.chunk_size:

                pieces.append(f"{prefix} {value}")
                continue

            value_parts = self._split_text_by_size(
                value,
                available_size
            )

            for value_part in value_parts:
                pieces.append(f"{prefix} {value_part}")

        return pieces

    def _split_text_by_size(
        self,
        text: str,
        max_size: int
    ) -> list[str]:
        """Split text without cutting words unless necessary."""

        words = text.split()

        pieces = []
        current_piece = ""

        for word in words:

            candidate = (
                f"{current_piece} {word}".strip()
                if current_piece
                else word
            )

            if len(candidate) <= max_size:
                current_piece = candidate
                continue

            if current_piece:
                pieces.append(current_piece)

            if len(word) > max_size:

                for start in range(0, len(word), max_size):
                    pieces.append(
                        word[start:start + max_size]
                    )

                current_piece = ""

            else:
                current_piece = word

        if current_piece:
            pieces.append(current_piece)

        return pieces

    # =========================================================
    # 5. STRUCTURED CHUNK METADATA
    # =========================================================

    def _build_structured_chunk(
        self,
        block: dict,
        content: str,
        chunk_index: int
    ) -> dict:
        """Build a metadata-preserving structured chunk."""

        document_id = block["document_id"]
        block_id = block["block_id"]

        # Stable ID for Qdrant and BM25.
        unique_key = (
            f"json:{document_id}:{block_id}:{chunk_index}"
        )

        chunk_id = str(
            uuid.uuid5(uuid.NAMESPACE_URL, unique_key)
        )

        source = (
            block.get("source")
            or block.get("source_pdf")
            or document_id
        )

        page_number = block.get("source_page")

        if page_number is None:
            page_number = block.get("page_number")

        chunk = block.copy()

        chunk.update({
            "id": chunk_id,
            "source": source,
            "page_number": page_number,
            "chunk_index": chunk_index,
            "language": block.get("language", "unknown"),
            "section": block.get("section_title"),
            "content": content
        })

        return chunk

    # =========================================================
    # 6. SHARED TEXT PROCESSING
    # =========================================================

    def _detect_language(self, text: str) -> str:
        """Detect Arabic or English based on Arabic character ratio."""

        arabic_count = sum(
            "\u0600" <= char <= "\u06FF"
            for char in text
        )

        letters_count = sum(
            char.isalpha()
            for char in text
        )

        if letters_count == 0:
            return "unknown"

        arabic_ratio = arabic_count / letters_count

        return "ar" if arabic_ratio >= 0.3 else "en"

    def _split_into_parts(self, text: str) -> list[str]:
        """Split text into paragraphs and sentences."""

        paragraphs = re.split(r"\n\s*\n", text)
        parts = []

        for paragraph in paragraphs:

            paragraph = re.sub(
                r"\s+",
                " ",
                paragraph
            ).strip()

            if not paragraph:
                continue

            if len(paragraph) <= self.chunk_size:
                parts.append(paragraph)
                continue

            sentences = re.split(
                r"(?<=[.!?؟])\s+",
                paragraph
            )

            parts.extend(
                sentence.strip()
                for sentence in sentences
                if sentence.strip()
            )

        return parts

    def _build_chunks(self, parts: list[str]) -> list[str]:
        """Combine text parts while respecting chunk size and overlap."""

        chunks = []
        current_chunk = ""

        for part in parts:

            if len(part) > self.chunk_size:

                if current_chunk:
                    chunks.append(current_chunk)
                    current_chunk = ""

                chunks.extend(
                    self._split_long_text(part)
                )
                continue

            candidate = (
                f"{current_chunk} {part}".strip()
                if current_chunk
                else part
            )

            if len(candidate) <= self.chunk_size:
                current_chunk = candidate

            else:
                chunks.append(current_chunk)

                overlap = self._get_overlap(current_chunk)

                current_chunk = self._fit_overlap(
                    overlap,
                    part
                )

        if current_chunk:
            chunks.append(current_chunk)

        return chunks

    def _split_long_text(self, text: str) -> list[str]:
        """Split oversized text by words without cutting normal words."""

        words = text.split()

        pieces = []
        current_piece = ""

        for word in words:

            candidate = (
                f"{current_piece} {word}".strip()
                if current_piece
                else word
            )

            if len(candidate) <= self.chunk_size:
                current_piece = candidate
                continue

            if current_piece:
                pieces.append(current_piece)

            if len(word) > self.chunk_size:

                if current_piece:
                    current_piece = ""

                for start in range(0, len(word), self.chunk_size):
                    pieces.append(
                        word[start:start + self.chunk_size]
                    )

                current_piece = ""
                continue

            overlap = self._get_overlap(current_piece)

            current_piece = self._fit_overlap(
                overlap,
                word
            )

        if current_piece:
            pieces.append(current_piece)

        return pieces

    def _get_overlap(self, text: str) -> str:
        """Get trailing whole words within the overlap limit."""

        if self.chunk_overlap == 0:
            return ""

        words = text.split()
        overlap_words = []
        current_length = 0

        for word in reversed(words):

            additional_length = (
                len(word) if not overlap_words
                else len(word) + 1
            )

            if current_length + additional_length > self.chunk_overlap:
                break

            overlap_words.insert(0, word)
            current_length += additional_length

        return " ".join(overlap_words)

    def _fit_overlap(
        self,
        overlap: str,
        new_text: str
    ) -> str:
        """Trim overlap from the beginning until the new chunk fits."""

        overlap_words = overlap.split()

        while True:

            candidate = " ".join(
                overlap_words + [new_text]
            ).strip()

            if len(candidate) <= self.chunk_size:
                return candidate

            if not overlap_words:
                return new_text

            overlap_words.pop(0)
