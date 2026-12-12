
from pathlib import Path
from collections import defaultdict
import pymupdf

pdf_path = Path(
    "data/knowledge_base/raw/SL-KB-001 - Refund & Returns Policy.pdf"
)

columns = {
    "Column 1": (50, 150),
    "Column 2": (150, 280),
    "Column 3": (280, 390),
    "Column 4": (390, 545),
}

with pymupdf.open(pdf_path) as pdf:
    page = pdf[8]
    words = page.get_text("words")

    print("\nRECONSTRUCTED ARABIC TABLE")
    print("=" * 80)

    for column_name, (left, right) in columns.items():

        lines = defaultdict(list)

        for word in words:
            x0, y0, x1, y1, text = word[:5]

            if 60 <= y0 <= 215 and left <= x0 < right:
                lines[round(y0, 1)].append((x0, text))

        # ترتيب الكلمات داخل كل سطر من اليمين لليسار
        ordered_lines = []

        for y in sorted(lines):
            words_in_line = sorted(
                lines[y],
                key=lambda item: item[0],
                reverse=True
            )

            line_text = " ".join(
                text for _, text in words_in_line
            )

            ordered_lines.append((y, line_text))

        # تجميع الأسطر المتقاربة في خلايا
        cells = []
        current_cell = []
        previous_y = None

        for y, line_text in ordered_lines:

            if (
                previous_y is not None
                and y - previous_y > 18.5
            ):
                cells.append(current_cell)
                current_cell = []

            current_cell.append(line_text)
            previous_y = y

        if current_cell:
            cells.append(current_cell)

        print(f"\n{column_name}")
        print("-" * 50)

        for index, cell_lines in enumerate(cells, start=1):
            cell_text = " ".join(cell_lines)
            print(f"Cell {index}: {cell_text}")
