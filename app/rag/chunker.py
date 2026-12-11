
import re


def chunk_document(document_text):
    """
    Split an HR policy document into meaningful sections.
    Each section becomes an individual chunk.
    """

    sections = re.split(
        r"(?m)(?=^## )",
        document_text
    )

    chunks = []

    for section in sections:
        section = section.strip()

        if not section:
            continue

        # Extract the section heading
        heading_match = re.match(r"^## (.+)", section)

        # Skip document title or content without a section heading
        if not heading_match:
            continue

        section_title = heading_match.group(1).strip()

        chunks.append({
            "chunk_id": f"HR-{len(chunks) + 1:03d}",
            "section": section_title,
            "text": section
        })

    return chunks
