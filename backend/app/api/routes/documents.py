from app.core.config import settings
from app.core.db import SessionDep
from app.models.document import Document
from app.schemas.document import DocumentRead
from fastapi import APIRouter, HTTPException, Response, status, UploadFile
from hashlib import sha256
from pathlib import Path
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

router = APIRouter(
    prefix="/documents",
    tags=["documents"],
)

def find_by_hash(db: SessionDep, content_hash: str) -> Document | None:
    return db.scalar(select(Document).where(Document.content_hash == content_hash))

@router.post("", response_model=DocumentRead, status_code=status.HTTP_201_CREATED)
def upload_document(file: UploadFile, db: SessionDep, response: Response):
    filename = file.filename or ""
    extension = Path(filename).suffix.lower()
    if extension not in settings.allowed_extensions:
        raise HTTPException(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, detail="Only .pdf and .txt files are allowed")
    if file.content_type not in settings.allowed_mime_types:
        raise HTTPException(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, detail="Only .pdf and .txt files are allowed")
    
    contents = file.file.read()
    if (len(contents) > settings.max_upload_size):
        raise HTTPException(status_code=status.HTTP_413_CONTENT_TOO_LARGE, detail="File exceeds 10 MB")
    elif (len(contents) == 0):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Can't upload empty file")
    
    hashed_contents = sha256(contents).hexdigest()
    result = find_by_hash(db, hashed_contents)
    if result:
        response.status_code = status.HTTP_200_OK
        return result
    
    saved_filename = f"{hashed_contents}{extension}"
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    (settings.upload_dir / saved_filename).write_bytes(contents)
    
    document = Document(
        filename=filename,
        content_type=file.content_type,
        size_bytes=len(contents),
        content_hash=hashed_contents,
        file_path=saved_filename,
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        embedding_model=settings.embedding_model,
    )
    db.add(document)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        response.status_code = status.HTTP_200_OK
        return find_by_hash(db, hashed_contents)
    db.refresh(document)
    return document

@router.get("", response_model=list[DocumentRead])
def get_documents(db: SessionDep):
    return db.scalars(select(Document).order_by(Document.created_at.desc())).all()

@router.get("/{document_id}", response_model=DocumentRead)
def get_document(document_id: int, db: SessionDep):
    doc = db.get(Document, document_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc

@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(document_id: int, db: SessionDep):
    doc = db.get(Document, document_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="Document not found")
    
    db.delete(doc)
    db.commit()
    if doc.file_path:
        (settings.upload_dir / doc.file_path).unlink(missing_ok=True)
    return