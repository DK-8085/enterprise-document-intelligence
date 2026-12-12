
from uuid import UUID
from pathlib import Path

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile,
    status,
)
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.document import (
    DocumentCreate,
    DocumentResponse,
    DocumentUpdate,
)
from app.services import document_service
from app.services.file_storage import save_upload_file
from app.services.extraction.extractor import extract_document


router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)


# ----------------------------------------
# Create document metadata
# ----------------------------------------

@router.post(
    "/",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_document(
    document_data: DocumentCreate,
    db: Session = Depends(get_db),
):
    return document_service.create_document(db, document_data)


# ----------------------------------------
# List documents
# ----------------------------------------

@router.get("/", response_model=list[DocumentResponse])
def list_documents(db: Session = Depends(get_db)):
    return document_service.get_documents(db)


# ----------------------------------------
# Upload PDF / DOCX
# ----------------------------------------

@router.post(
    "/upload",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    # 1. Validate filename
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required",
        )

    original_filename = (
        file.filename.replace("\\", "/").split("/")[-1].strip()
    )

    if not original_filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required",
        )

    extension = Path(original_filename).suffix.lower()

    # 2. Validate extension and MIME type
    allowed_types = {
        ".pdf": "application/pdf",
        ".docx": (
            "application/vnd.openxmlformats-officedocument."
            "wordprocessingml.document"
        ),
    }

    if extension not in allowed_types:
        raise HTTPException(
            status_code=415,
            detail="Only PDF and DOCX files are supported",
        )

    expected_content_type = allowed_types[extension]

    if file.content_type != expected_content_type:
        raise HTTPException(
            status_code=415,
            detail="Invalid file content type",
        )

    # 3. Save uploaded file
    try:
        file_path, file_size = await save_upload_file(
            file,
            extension,
        )

    except ValueError as exc:
        if str(exc) == "Uploaded file is empty":
            raise HTTPException(
                status_code=400,
                detail=str(exc),
            )

        raise HTTPException(
            status_code=413,
            detail=str(exc),
        )

    # 4. Extract text and save metadata
    try:
        extracted_text = extract_document(file_path)

        document_data = DocumentCreate(
            filename=original_filename,
            content_type=expected_content_type,
        )

        document = document_service.create_document(
            db,
            document_data,
            extracted_text=extracted_text,
        )

        return document

    except Exception:
        db.rollback()
        file_path.unlink(missing_ok=True)
        raise


# ----------------------------------------
# Retrieve document
# ----------------------------------------

@router.get(
    "/{document_id}",
    response_model=DocumentResponse,
)
def retrieve_document(
    document_id: UUID,
    db: Session = Depends(get_db),
):
    document = document_service.get_document(db, document_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    return document


# ----------------------------------------
# Update document
# ----------------------------------------

@router.patch(
    "/{document_id}",
    response_model=DocumentResponse,
)
def update_document(
    document_id: UUID,
    document_data: DocumentUpdate,
    db: Session = Depends(get_db),
):
    document = document_service.update_document(
        db,
        document_id,
        document_data,
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    return document


# ----------------------------------------
# Delete document
# ----------------------------------------

@router.delete(
    "/{document_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_document(
    document_id: UUID,
    db: Session = Depends(get_db),
):
    deleted = document_service.delete_document(db, document_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )
