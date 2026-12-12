
from pathlib import Path

import pymupdf


class DocumentLoader:
    """
    Loads PDF documents page by page.

    Extracts:
    - Original page text.
    - Structured tables detected by PyMuPDF.
    - Arabic refund tables using coordinate-based extraction.
    - Source filename and page number for citations.
    """

    def load_pdf(self, file_path: str) -> list[dict]:

        pdf_path = Path(file_path)

        if not pdf_path.exists():
            raise FileNotFoundError(
                f"PDF file not found: {pdf_path}"
            )

        if not pdf_path.is_file():
            raise ValueError(
                f"Expected a PDF file: {pdf_path}"
            )

        if pdf_path.suffix.lower() != ".pdf":
            raise ValueError(
                "Only PDF files are supported."
            )

        documents = []

        try:
            with pymupdf.open(pdf_path) as pdf:

                for page_index, page in enumerate(pdf):

                    raw_text = page.get_text("text").strip()

                    tables = self._extract_tables(page)

                    table_text = self._tables_to_text(tables)

                    text_parts = []

                    if raw_text:
                        text_parts.append(raw_text)

                    if table_text:
                        text_parts.append(
                            "STRUCTURED TABLE DATA:\n"
                            + table_text
                        )

                    combined_text = "\n\n".join(
                        text_parts
                    ).strip()

                    if not combined_text and not tables:
                        continue

                    documents.append({
                        "source": pdf_path.name,
                        "page_number": page_index + 1,
                        "text": combined_text,
                        "tables": tables
                    })

        except Exception as error:
            raise ValueError(
                f"Failed to read PDF '{pdf_path.name}': {error}"
            ) from error

        if not documents:
            raise ValueError(
                "No extractable text or tables found in the PDF."
            )

        return documents

    def _extract_tables(self, page) -> list[dict]:
        """
        Extract tables.

        First checks for the known Arabic refund-table layout.
        Otherwise, falls back to PyMuPDF table detection.
        """

        arabic_refund_table = (
            self._extract_arabic_refund_table(page)
        )

        if arabic_refund_table:
            return [arabic_refund_table]

        extracted_tables = []

        try:
            table_finder = page.find_tables()

            for table_index, table in enumerate(
                table_finder.tables,
                start=1
            ):

                rows = table.extract()

                if not rows:
                    continue

                cleaned_rows = []

                for row in rows:

                    cleaned_row = [
                        str(cell).strip()
                        if cell is not None
                        else ""
                        for cell in row
                    ]

                    if any(cleaned_row):
                        cleaned_rows.append(cleaned_row)

                if not cleaned_rows:
                    continue

                extracted_tables.append({
                    "table_number": table_index,
                    "bbox": [
                        round(value, 2)
                        for value in table.bbox
                    ],
                    "rows": cleaned_rows
                })

        except Exception as error:
            print(
                f"Warning: Table extraction failed: {error}"
            )

        return extracted_tables

    def _extract_arabic_refund_table(self, page):
        """
        Extract the Arabic refund table using word coordinates.

        This specialized extractor is activated only when
        the expected Arabic table headers are detected.

        Column layout:
        - Payment method: right side.
        - Refund duration: middle.
        - Notes: left side.
        """

        words = page.get_text("words")

        if not words:
            return None

        page_text = " ".join(
            str(word[4]) for word in words
        )

        required_headers = [
            "وجهة",
            "الاسترداد",
            "المدة",
            "المبلغ"
        ]

        if not all(
            header in page_text
            for header in required_headers
        ):
            return None

        # Locate the table header.
        header_words = [
            word
            for word in words
            if word[4] in {"وجهة", "الاسترداد"}
            and 450 <= word[0] <= 545
        ]

        if not header_words:
            return None

        header_y = min(
            word[1] for word in header_words
        )

        # Find the first data row below the header.
        payment_words = [
            word
            for word in words
            if word[0] >= 380
            and word[1] > header_y + 20
            and word[1] < header_y + 250
        ]

        if not payment_words:
            return None

        first_data_y = min(
            word[1] for word in payment_words
        )

        # Row boundaries are relative to the first data row.
        row_offsets = [
            (-6, 29),
            (30, 69),
            (70, 92),
            (93, 128),
            (129, 163),
            (164, 189)
        ]

        rows = [[
            "وسيلة الدفع",
            "مدة وصول المبلغ",
            "ملاحظات"
        ]]

        for start_offset, end_offset in row_offsets:

            y_min = first_data_y + start_offset
            y_max = first_data_y + end_offset

            payment_method = self._extract_column(
                words,
                y_min,
                y_max,
                380,
                545
            )

            refund_duration = self._extract_column(
                words,
                y_min,
                y_max,
                290,
                380
            )

            notes = self._extract_column(
                words,
                y_min,
                y_max,
                65,
                260
            )

            if not payment_method or not refund_duration:
                continue

            rows.append([
                payment_method,
                refund_duration,
                notes
            ])

        # The expected table contains six payment methods.
        if len(rows) != 7:
            print(
                "Warning: Arabic refund table extraction "
                f"returned {len(rows) - 1} rows instead of 6."
            )

        if len(rows) <= 1:
            return None

        return {
            "table_number": 1,
            "table_type": "arabic_refund_table",
            "bbox": [
                65,
                round(first_data_y - 6, 2),
                545,
                round(first_data_y + 189, 2)
            ],
            "rows": rows
        }

    @staticmethod
    def _extract_column(
        words,
        y_min,
        y_max,
        x_min,
        x_max
    ) -> str:
        """
        Extract a column and preserve Arabic RTL reading order.
        """

        selected_words = [
            word
            for word in words
            if y_min <= word[1] < y_max
            and x_min <= word[0] < x_max
        ]

        lines = {}

        for word in selected_words:

            x0, y0, x1, y1, text = word[:5]

            line_y = round(y0)

            lines.setdefault(
                line_y, []
            ).append((x0, text))

        result = []

        for line_y in sorted(lines):

            line_words = sorted(
                lines[line_y],
                key=lambda item: item[0],
                reverse=True
            )

            result.append(
                " ".join(
                    text for _, text in line_words
                )
            )

        return " ".join(result).strip()

    def _tables_to_text(self, tables: list[dict]) -> str:
        """
        Convert structured tables into RAG-friendly text.
        """

        formatted_tables = []

        for table in tables:

            rows = table["rows"]

            if table.get("table_type") == "arabic_refund_table":

                formatted_rows = []

                for row in rows[1:]:

                    payment_method = row[0]
                    duration = row[1]
                    notes = row[2]

                    row_text = (
                        f"وسيلة الدفع: {payment_method}\n"
                        f"مدة وصول المبلغ: {duration}\n"
                    )

                    if notes:
                        row_text += f"ملاحظات: {notes}\n"

                    formatted_rows.append(
                        row_text.strip()
                    )

                formatted_tables.append(
                    "جدول مدد استرداد المدفوعات:\n"
                    + "\n\n".join(formatted_rows)
                )

                continue

            # Generic PyMuPDF tables
            formatted_rows = []

            for row_index, row in enumerate(
                rows,
                start=1
            ):

                non_empty_cells = [
                    cell for cell in row if cell
                ]

                if non_empty_cells:
                    formatted_rows.append(
                        f"Row {row_index}: "
                        + " | ".join(non_empty_cells)
                    )

            if formatted_rows:
                formatted_tables.append(
                    f"Table {table['table_number']}:\n"
                    + "\n".join(formatted_rows)
                )

        return "\n\n".join(formatted_tables)
