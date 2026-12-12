
from pathlib import Path
import pymupdf

pdf_path = Path("data/knowledge_base/raw/NM-KB-001.pdf")
output_dir = Path("data/processed")
output_dir.mkdir(parents=True, exist_ok=True)

with pymupdf.open(pdf_path) as pdf:
    page = pdf[4]

    pixmap = page.get_pixmap(
        matrix=pymupdf.Matrix(2, 2),
        alpha=False
    )

    output_path = output_dir / "nm_kb_001_page_5.png"
    pixmap.save(output_path)

    print(f"Rendered page saved to: {output_path}")
