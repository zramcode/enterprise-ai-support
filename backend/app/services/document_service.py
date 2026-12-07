from sqlalchemy.orm import Session

from app.repositories import document_repository
from app.services.file_storage import delete_stored_file

def list_documents(db: Session):
    return document_repository.get_documents(db)

def get_document(db: Session, document_id: int):
    document =document_repository.get_document(db, document_id)
    if document is None:
         raise LookupError(f"Document with id {document_id} not found.")
    return document

def delete_document(db: Session, document_id: int):
    document = document_repository.get_document(db, document_id)
    if document is None:
             raise LookupError(f"Document with id {document_id} not found.")
    relative_path = document.source_path

    try:
        document_repository.delete_document(db=db, document=document)
        db.commit()

    except Exception:
        db.rollback()
        raise
         # Delete the physical file after the DB transaction succeeds.
    if relative_path:
        try:
            delete_stored_file(relative_path)
        except OSError as exc:
            raise RuntimeError(
                f"Document was deleted from database, "
                f"but its physical file could not be deleted: {exc}"
            ) from exc

    return True
