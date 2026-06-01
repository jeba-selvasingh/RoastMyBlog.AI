from io import BytesIO


def parse_pdf_bytes(raw_bytes: bytes) -> str:
    import fitz

    doc = fitz.open(stream=BytesIO(raw_bytes), filetype="pdf")
    text_parts = [page.get_text("text") for page in doc]
    doc.close()
    return "\n".join(part.strip() for part in text_parts if part and part.strip())
