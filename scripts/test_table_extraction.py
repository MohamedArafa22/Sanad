
from pathlib import Path
import pymupdf
from pprint import pprint

pdf_path = Path(
    "data/knowledge_base/raw/"
    "SL-KB-003 - Payment & Billing Policy.pdf"
)

with pymupdf.open(pdf_path) as pdf:

    page = pdf[8]  # Page 9

    print("=" * 70)
    print("RAW PAGE TEXT")
    print("=" * 70)

    print(page.get_text("text"))

    print("\n" + "=" * 70)
    print("DETECTED TABLES")
    print("=" * 70)

    table_finder = page.find_tables()

    print("Number of detected tables:", len(table_finder.tables))

    for index, table in enumerate(
        table_finder.tables,
        start=1
    ):
        print(f"\nTABLE {index}")
        pprint(table.extract())
