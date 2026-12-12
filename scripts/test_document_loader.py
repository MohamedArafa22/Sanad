
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.knowledge_base.document_loader import DocumentLoader


pdf_path = (
    PROJECT_ROOT
    / "data/knowledge_base/raw/"
    / "SL-KB-003 - Payment & Billing Policy.pdf"
)

loader = DocumentLoader()

documents = loader.load_pdf(str(pdf_path))

print("=" * 90)
print("DOCUMENT LOADER TEST")
print("=" * 90)

page = documents[8]

print("\nPAGE:", page["page_number"])
print("SOURCE:", page["source"])

print("\n" + "=" * 90)
print("DETECTED TABLES")
print("=" * 90)

for table in page["tables"]:

    print("\nTable type:", table.get("table_type", "generic"))

    for row in table["rows"]:
        print(row)

print("\n" + "=" * 90)
print("EXTRACTED TEXT")
print("=" * 90)

print(page["text"])
