from pathlib import Path
from docx import Document


def extract_docx_text(file_path: str | Path) -> str:
    """
    Extract text from paragraphs and tables in a DOCX document.
    """
    document = Document(file_path)

    extracted_text = []

    # Extract paragraphs
    for paragraph in document.paragraphs:
        text = paragraph.text.strip()

        if text:
            extracted_text.append(text)

    # Extract tables
    for table in document.tables:
        for row in table.rows:
            row_text = [
                cell.text.strip()
                for cell in row.cells
                if cell.text.strip()
            ]

            if row_text:
                extracted_text.append(" | ".join(row_text))

    return "\n".join(extracted_text)
