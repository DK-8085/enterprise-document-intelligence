
from pathlib import Path

from app.services.extraction.pdf import extract_pdf_text
from app.services.extraction.docx import extract_docx_text


def extract_document(file_path: str | Path) -> str:
    """
    Identify the document type and extract its text.
    """
    file_path = Path(file_path)

    extension = file_path.suffix.lower()

    if extension == ".pdf":
        return extract_pdf_text(file_path)

    elif extension == ".docx":
        return extract_docx_text(file_path)

    else:
        raise ValueError(
            f"Unsupported document format: {extension}"
        )
