
import json
from pathlib import Path


class JSONDocumentLoader:
    """
    Loads structured Knowledge Base JSON documents.

    Preserves document, section, block, and source metadata.
    Supports Arabic and English documents.
    """

    SUPPORTED_CONTENT_TYPES = {
        "paragraph",
        "table",
        "list",
        "procedure",
        "faq"
    }

    def load_file(self, file_path: str | Path) -> list[dict]:
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(
                f"JSON file not found: {path}"
            )

        if path.suffix.lower() != ".json":
            raise ValueError(
                f"Expected a JSON file, received: {path.suffix}"
            )

        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        self._validate_document(data, path)

        document = data["document"]
        loaded_blocks = []

        for section in data["sections"]:
            for block in section["blocks"]:

                loaded_blocks.append({
                    # Document metadata
                    "document_id": document["document_id"],
                    "document_title": document["title"],
                    "company": document["company"],
                    "version": document["version"],
                    "classification": document["classification"],
                    "effective_date": document["effective_date"],

                    # Source metadata
                    "source": document["source_pdf"],
                    "source_pdf": document["source_pdf"],
                    "source_markdown": document["source_markdown"],

                    # Language
                    "language": document["language"],

                    # Section metadata
                    "section_id": section["section_id"],
                    "section_number": section["section_number"],
                    "section_title": section["title"],

                    # Block metadata
                    "block_id": block["block_id"],
                    "content_type": block["content_type"],
                    "subsection": block.get("subsection"),

                    # Original structured content
                    "content_data": self._extract_content(block),

                    # Source page
                    "source_page": block["source_page"],
                    "page_number": block["source_page"],

                    # Original source information
                    "source_metadata": block["source"]
                })

        return loaded_blocks

    def load_directory(
        self,
        directory_path: str | Path
    ) -> list[dict]:
        directory = Path(directory_path)

        if not directory.exists():
            raise FileNotFoundError(
                f"Directory not found: {directory}"
            )

        if not directory.is_dir():
            raise NotADirectoryError(
                f"Expected a directory: {directory}"
            )

        json_files = sorted(directory.glob("*.json"))

        if not json_files:
            raise ValueError(
                f"No JSON files found in: {directory}"
            )

        all_blocks = []

        for file_path in json_files:
            blocks = self.load_file(file_path)
            all_blocks.extend(blocks)

        return all_blocks

    def _validate_document(
        self,
        data: dict,
        file_path: Path
    ):
        if not isinstance(data, dict):
            raise ValueError(
                f"Invalid JSON document structure: {file_path}"
            )

        required_keys = {
            "document",
            "sections"
        }

        missing_keys = required_keys - data.keys()

        if missing_keys:
            raise ValueError(
                f"Missing top-level keys in {file_path}: "
                f"{sorted(missing_keys)}"
            )

        document = data["document"]

        required_document_fields = {
            "document_id",
            "title",
            "company",
            "language",
            "version",
            "source_pdf",
            "source_markdown"
        }

        missing_fields = (
            required_document_fields - document.keys()
        )

        if missing_fields:
            raise ValueError(
                f"Missing document fields in {file_path}: "
                f"{sorted(missing_fields)}"
            )

        if not isinstance(data["sections"], list):
            raise ValueError(
                f"'sections' must be a list in {file_path}"
            )

        for section_index, section in enumerate(data["sections"]):

            if not isinstance(section, dict):
                raise ValueError(
                    f"Invalid section at index {section_index} "
                    f"in {file_path}"
                )

            for field in ("section_id", "title", "blocks"):
                if field not in section:
                    raise ValueError(
                        f"Missing '{field}' in section "
                        f"{section_index} of {file_path}"
                    )

            if not isinstance(section["blocks"], list):
                raise ValueError(
                    f"'blocks' must be a list in section "
                    f"{section_index} of {file_path}"
                )

            for block_index, block in enumerate(section["blocks"]):

                required_block_fields = {
                    "block_id",
                    "content_type",
                    "source_page",
                    "source"
                }

                missing_block_fields = (
                    required_block_fields - block.keys()
                )

                if missing_block_fields:
                    raise ValueError(
                        f"Missing block fields "
                        f"{sorted(missing_block_fields)} "
                        f"in section {section_index}, "
                        f"block {block_index} of {file_path}"
                    )

                content_type = block["content_type"]

                if content_type not in self.SUPPORTED_CONTENT_TYPES:
                    raise ValueError(
                        f"Unsupported content type "
                        f"'{content_type}' in {file_path}"
                    )

                self._validate_block_content(
                    block,
                    file_path
                )

                if not isinstance(block["source_page"], int):
                    raise ValueError(
                        f"Invalid source_page in block "
                        f"{block['block_id']} of {file_path}"
                    )

    def _validate_block_content(
        self,
        block: dict,
        file_path: Path
    ):
        content_type = block["content_type"]

        required_fields = {
            "paragraph": {"text"},
            "table": {"title", "columns", "rows"},
            "list": {"items"},
            "procedure": {"title", "steps"},
            "faq": {"question", "answer"}
        }

        missing_fields = (
            required_fields[content_type] - block.keys()
        )

        if missing_fields:
            raise ValueError(
                f"Missing content fields "
                f"{sorted(missing_fields)} "
                f"in block {block['block_id']} "
                f"of {file_path}"
            )

    @staticmethod
    def _extract_content(block: dict) -> dict:
        """
        Extracts the original content without losing
        structured information.
        """

        content_type = block["content_type"]

        if content_type == "paragraph":
            return {
                "text": block["text"]
            }

        if content_type == "table":
            return {
                "title": block["title"],
                "columns": block["columns"],
                "rows": block["rows"]
            }

        if content_type == "list":
            return {
                "items": block["items"]
            }

        if content_type == "procedure":
            return {
                "title": block["title"],
                "steps": block["steps"]
            }

        if content_type == "faq":
            return {
                "question": block["question"],
                "answer": block["answer"]
            }

        raise ValueError(
            f"Unsupported content type: {content_type}"
        )
