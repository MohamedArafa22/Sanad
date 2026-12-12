
import pymupdf

pdf_path = "data/knowledge_base/raw/NM-KB-001.pdf"

with pymupdf.open(pdf_path) as pdf:
    page = pdf[4]

    print("FONT INFORMATION")
    print("=" * 60)

    fonts = page.get_fonts(full=True)

    for font in fonts:
        print(font)

    print("\nTEXT DICTIONARY")
    print("=" * 60)

    data = page.get_text("dict")

    for block in data["blocks"]:
        if "lines" not in block:
            continue

        for line in block["lines"]:
            for span in line["spans"]:
                print({
                    "font": span["font"],
                    "text": span["text"],
                    "bbox": span["bbox"]
                })

