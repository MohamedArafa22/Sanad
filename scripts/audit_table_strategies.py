
import sys
from pathlib import Path
from collections import defaultdict

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import pymupdf


KB_PATH = PROJECT_ROOT / "data" / "knowledge_base" / "raw"

STRATEGIES = [
    "lines",
    "lines_strict",
    "text"
]


def detect_language(text):

    arabic_count = sum(
        "\u0600" <= char <= "\u06FF"
        for char in text
    )

    letters_count = sum(
        char.isalpha()
        for char in text
    )

    if letters_count == 0:
        return "unknown"

    return (
        "ar"
        if arabic_count / letters_count >= 0.3
        else "en"
    )


def preview_table(table, max_rows=3):

    rows = table.extract() or []

    for row in rows[:max_rows]:

        cells = [
            str(cell).strip()[:70]
            if cell is not None else ""
            for cell in row
        ]

        print("    ", cells)


def main():

    pdf_files = sorted(KB_PATH.glob("*.pdf"))

    for pdf_path in pdf_files:

        print("\n" + "=" * 100)
        print("DOCUMENT:", pdf_path.name)
        print("=" * 100)

        stats = {
            strategy: {
                "tables": 0,
                "pages": 0,
                "arabic_pages": [],
                "english_pages": []
            }
            for strategy in STRATEGIES
        }

        samples = defaultdict(dict)

        with pymupdf.open(pdf_path) as pdf:

            for page_index, page in enumerate(pdf):

                page_number = page_index + 1

                language = detect_language(
                    page.get_text("text")
                )

                for strategy in STRATEGIES:

                    try:
                        finder = page.find_tables(
                            strategy=strategy
                        )

                        tables = finder.tables

                    except Exception as error:

                        print(
                            f"Warning: {strategy} failed "
                            f"on page {page_number}: {error}"
                        )

                        continue

                    if not tables:
                        continue

                    current = stats[strategy]

                    current["tables"] += len(tables)
                    current["pages"] += 1

                    if language == "ar":
                        current["arabic_pages"].append(
                            page_number
                        )

                    elif language == "en":
                        current["english_pages"].append(
                            page_number
                        )

                    sample_key = (
                        language,
                        "first"
                    )

                    if sample_key not in samples[strategy]:

                        samples[strategy][sample_key] = (
                            page_number,
                            tables[0]
                        )

        for strategy in STRATEGIES:

            result = stats[strategy]

            print(f"\nStrategy: {strategy}")
            print("Total tables:", result["tables"])
            print("Pages with tables:", result["pages"])
            print(
                "Arabic pages:",
                result["arabic_pages"]
            )
            print(
                "English pages:",
                result["english_pages"]
            )

            for language in ("en", "ar"):

                sample = samples[strategy].get(
                    (language, "first")
                )

                if sample:

                    page_number, table = sample

                    print(
                        f"\nFirst {language.upper()} sample "
                        f"(page {page_number}):"
                    )

                    preview_table(table)

    print("\n" + "=" * 100)
    print("TABLE STRATEGY AUDIT COMPLETED")
    print("=" * 100)


if __name__ == "__main__":
    main()
