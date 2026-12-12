from pathlib import Path
import pymupdf

pdf_path = Path("data/knowledge_base/raw/NM-KB-001.pdf")

with pymupdf.open(pdf_path) as pdf:
    text = pdf[4].get_text("text")

output_path = Path("data/processed/pymupdf_page5.txt")
output_path.write_text(text, encoding="utf-8")

print(f"Saved to: {output_path}")