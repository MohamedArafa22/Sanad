
import json
from pathlib import Path
from collections import Counter

KB_DIR = Path("data/knowledge_base/structured")
files = sorted(KB_DIR.glob("SL-KB-*.json"))

errors = []
warnings = []
content_types = Counter()
all_section_ids = []
all_block_ids = []

total_sections = 0
total_blocks = 0

def has_content(value):
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, (list, dict)):
        return len(value) > 0
    return True


def validate_block(block, file_name, document):
    block_id = block.get("block_id", "UNKNOWN")
    content_type = block.get("content_type")

    required_fields = {
        "paragraph": ["text"],
        "table": ["columns", "rows"],
        "list": ["items"],
        "procedure": ["steps"],
        "faq": ["question", "answer"],
    }

    if content_type not in required_fields:
        errors.append(
            f"{file_name}: Unknown content_type '{content_type}' in {block_id}"
        )
        return

    for field in required_fields[content_type]:
        if not has_content(block.get(field)):
            errors.append(
                f"{file_name}: Missing/empty '{field}' in {block_id}"
            )

    source = block.get("source", {})

    if not isinstance(source, dict):
        errors.append(f"{file_name}: Invalid source in {block_id}")
        return

    if source.get("document_id") != document.get("document_id"):
        errors.append(f"{file_name}: document_id mismatch in {block_id}")

    if source.get("language") != document.get("language"):
        errors.append(f"{file_name}: language mismatch in {block_id}")

    if source.get("page") != block.get("source_page"):
        errors.append(f"{file_name}: source page mismatch in {block_id}")

    if not isinstance(block.get("source_page"), int):
        errors.append(f"{file_name}: Invalid source_page in {block_id}")

    if content_type == "table":
        columns = block.get("columns", [])
        rows = block.get("rows", [])

        if not isinstance(columns, list):
            errors.append(f"{file_name}: Table columns must be a list in {block_id}")

        if not isinstance(rows, list):
            errors.append(f"{file_name}: Table rows must be a list in {block_id}")

    if content_type == "list" and not isinstance(block.get("items"), list):
        errors.append(f"{file_name}: List items must be a list in {block_id}")

    if content_type == "procedure" and not isinstance(block.get("steps"), list):
        errors.append(f"{file_name}: Procedure steps must be a list in {block_id}")


print("=" * 80)
print("STRUCTURED KB VALIDATION")
print("=" * 80)

for file_path in files:
    with file_path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    document = data.get("document", {})
    sections = data.get("sections", [])

    total_sections += len(sections)

    for section in sections:
        section_id = section.get("section_id")

        if not section_id:
            errors.append(f"{file_path.name}: Missing section_id")
        else:
            all_section_ids.append(section_id)

        for block in section.get("blocks", []):
            total_blocks += 1
            content_type = block.get("content_type", "MISSING")
            content_types[content_type] += 1

            block_id = block.get("block_id")

            if not block_id:
                errors.append(f"{file_path.name}: Missing block_id")
            else:
                all_block_ids.append(block_id)

            validate_block(block, file_path.name, document)

    print(f"OK: {file_path.name} ({len(sections)} sections)")

duplicate_sections = [
    key for key, count in Counter(all_section_ids).items() if count > 1
]

duplicate_blocks = [
    key for key, count in Counter(all_block_ids).items() if count > 1
]

if duplicate_sections:
    errors.append(f"Duplicate section IDs: {duplicate_sections}")

if duplicate_blocks:
    errors.append(f"Duplicate block IDs: {duplicate_blocks}")

print("\n" + "=" * 80)
print("SUMMARY")
print("=" * 80)

print("Files:", len(files))
print("Sections:", total_sections)
print("Blocks:", total_blocks)
print("Content types:", dict(content_types))
print("Errors:", len(errors))

for error in errors[:50]:
    print("ERROR:", error)

if len(errors) > 50:
    print(f"... and {len(errors) - 50} more errors")

print("\nVALIDATION RESULT:", "PASSED" if not errors else "FAILED")
