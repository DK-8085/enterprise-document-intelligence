from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.document import (
    DocumentCreate,
    DocumentResponse,
    DocumentUpdate,
)
from app.services import document_service


router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)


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


@router.get("/", response_model=list[DocumentResponse])
def list_documents(db: Session = Depends(get_db)):
    return document_service.get_documents(db)


@router.get("/{document_id}", response_model=DocumentResponse)
def retrieve_document(
    document_id: UUID,
    db: Session = Depends(get_db),
):
    document = document_service.get_document(db, document_id)

    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")

    return document


@router.patch("/{document_id}", response_model=DocumentResponse)
def update_document(
    document_id: UUID,
    document_data: DocumentUpdate,
    db: Session = Depends(get_db),
):
    document = document_service.update_document(
        db, document_id, document_data
    )

    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")

    return document


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_document(
    document_id: UUID,
    db: Session = Depends(get_db),
):
    deleted = document_service.delete_document(db, document_id)

    if not deleted:
        raise HTTPException(status_code=404, detail="Document not found")
