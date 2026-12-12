
import fitz
import pytest
from docx import Document

from app.services.extraction.extractor import extract_document


def test_extract_pdf_text(tmp_path):
    pdf_path = tmp_path / "sample.pdf"

    # Create a sample PDF
    pdf = fitz.open()
    page = pdf.new_page()
    page.insert_text((72, 72), "Enterprise Document Intelligence")
    pdf.save(pdf_path)
    pdf.close()

    # Extract text
    result = extract_document(pdf_path)

    assert "Enterprise Document Intelligence" in result


def test_extract_docx_text(tmp_path):
    docx_path = tmp_path / "sample.docx"

    # Create a sample DOCX
    document = Document()
    document.add_paragraph("Python Developer")
    document.add_paragraph("FastAPI and PostgreSQL")
    document.save(docx_path)

    # Extract text
    result = extract_document(docx_path)

    assert "Python Developer" in result
    assert "FastAPI and PostgreSQL" in result


def test_extract_unsupported_format(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("Some text")

    with pytest.raises(ValueError):
        extract_document(file_path)
