
import pdfplumber

pdf_path = "data/knowledge_base/raw/NM-KB-001.pdf"

with pdfplumber.open(pdf_path) as pdf:
    page = pdf.pages[4]

    print("TEXT EXTRACTION:")
    print(page.extract_text())

    print("\nTABLE EXTRACTION:")
    tables = page.extract_tables()

    for index, table in enumerate(tables, start=1):
        print(f"\nTable {index}:")
        for row in table:
            print(row)
