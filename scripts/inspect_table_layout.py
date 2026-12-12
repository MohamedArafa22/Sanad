
from pathlib import Path
import pymupdf

pdf_path = Path(
    "data/knowledge_base/raw/"
    "SL-KB-003 - Payment & Billing Policy.pdf"
)

with pymupdf.open(pdf_path) as pdf:

    page = pdf[8]

    words = page.get_text("words")

    print("PAGE SIZE:")
    print("Width:", page.rect.width)
    print("Height:", page.rect.height)

    print("\nWORDS WITH COORDINATES:")
    print("-" * 100)

    for word in words:

        x0, y0, x1, y1, text = word[:5]

        print(
            f"Y: {y0:7.2f} - {y1:7.2f} | "
            f"X: {x0:7.2f} - {x1:7.2f} | "
            f"Text: {text}"
        )
