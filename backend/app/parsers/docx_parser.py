from io import BytesIO


def parse_docx_bytes(raw_bytes: bytes) -> str:
    from docx import Document

    doc = Document(BytesIO(raw_bytes))
    paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    return "\n".join(paragraphs)
