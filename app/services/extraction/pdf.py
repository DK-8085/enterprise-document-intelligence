
from pathlib import Path

import fitz


def extract_pdf_text(file_path: str | Path) -> str:
    """
    Extract text from all pages of a PDF document.
    """

    extracted_text = []

    with fitz.open(file_path) as pdf_document:

        for page in pdf_document:
            page_text = page.get_text()

            if page_text.strip():
                extracted_text.append(page_text)

    return "\n".join(extracted_text)
