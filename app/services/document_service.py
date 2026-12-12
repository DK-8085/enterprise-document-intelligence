
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.document import Document
from app.schemas.document import DocumentCreate, DocumentUpdate


def create_document(
    db: Session,
    document_data: DocumentCreate,
    extracted_text: str | None = None,
) -> Document:
    document = Document(
        filename=document_data.filename,
        content_type=document_data.content_type,
        extracted_text=extracted_text,
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    return document


def get_document(db: Session, document_id: UUID) -> Document | None:
    return db.get(Document, document_id)


def get_documents(db: Session) -> list[Document]:
    statement = select(Document).order_by(Document.created_at.desc())
    return list(db.scalars(statement).all())


def update_document(
    db: Session,
    document_id: UUID,
    document_data: DocumentUpdate,
) -> Document | None:
    document = db.get(Document, document_id)

    if document is None:
        return None

    document.status = document_data.status
    db.commit()
    db.refresh(document)
    return document


def delete_document(db: Session, document_id: UUID) -> bool:
    document = db.get(Document, document_id)

    if document is None:
        return False

    db.delete(document)
    db.commit()
    return True
