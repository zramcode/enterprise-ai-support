from sqlalchemy.orm import Session
from pathlib import Path
import logging
from app.config import settings
from app.schemas.document import DocumentCreate
from app.repositories import document_repository

from app.services.ingestion import load_and_splitt_document
from app.services.embedding import generate_embeddings
from app.services.document_parser import extract_text
from app.services.file_storage import (
    save_uploaded_file,
    delete_stored_file,
)
from app.services.chunking import build_chunks
from app.services.document_parser import extract_document_structure


def process_uploaded_document(
    db: Session,
    filename: str,
    content: bytes,
):
    relative_path = None

    try:
        # 1. Save original file
        file_path, relative_path = save_uploaded_file(
            filename=filename,
            content=content,
        )

        # 2. Extract structured document blocks
        blocks = extract_document_structure(file_path)

        if not blocks:
            raise ValueError(
                "No readable text found in the uploaded file."
            )

        # 3. Build structure-aware chunks
        chunks = build_chunks(
                blocks=blocks,
                chunk_size=settings.CHUNK_SIZE,
                chunk_overlap=settings.CHUNK_OVERLAP,
            )

        if not chunks:
            raise ValueError(
                "No chunks were generated."
            )

        # 4. Prepare enriched text for embedding
        embedding_texts = [
            (
                f"Section: {chunk['section_title']}\n\n"
                f"{chunk['content']}"
            )
            for chunk in chunks
        ]
            
        # 4. Generate embeddings in batches
        batch_size = settings.EMBEDDING_BATCH_SIZE

        if batch_size < 1:
            raise ValueError(
                "Embedding batch size must be greater than zero."
            )
        embeddings = []

        for start in range(0, len(chunks), batch_size):

            batch = embedding_texts[start:start + batch_size]

            batch_embeddings = generate_embeddings(batch)

            embeddings.extend(batch_embeddings)
        if len(embeddings) != len(chunks):
            raise ValueError(
                "Number of embeddings does not match number of chunks."
            )
        # 5. Prepare document data
        original_name = Path(
            filename.replace("\\", "/")
        ).name

        document_data = DocumentCreate(
            title=Path(original_name).stem[:255] or "Untitled",
            source_type="upload",
            source_path=relative_path,
            doc_type=Path(original_name).suffix.lower().lstrip("."),
            metadata={
                "original_filename": original_name,
            },
        )

        # 6. Save document through repository
        document = document_repository.create_document(
            db=db,
            document_data=document_data,
        )

        # 7. Save chunks and embeddings through repository
        chunks_created = document_repository.replace_document_chunks(
            db=db,
            document_id=document.id,
            chunks=chunks,
            embeddings=embeddings,
            model_name=settings.EMBEDDING_MODEL,
        )

        # 8. Commit database transaction
        db.commit()
        #الان اگر commit موفق شود ولی refresh خطا بدهد، فایل پاک می‌شود اما رکوردش در دیتابیس می‌ماند.
        #db.refresh(document)
        #return document, chunks_created
    except Exception:
        db.rollback()

        # Remove the physical file if processing or DB save fails
        if relative_path:
            try:
                delete_stored_file(relative_path)
            except OSError:
                logger = logging.getLogger(__name__)
                logger.exception("Could not delete file: %s", relative_path)
        raise
    
    db.refresh(document)
    return document, chunks_created