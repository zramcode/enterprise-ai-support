from fastapi import APIRouter, Depends , HTTPException , status,  UploadFile, File
from sqlalchemy.orm import Session
from app.database.dependencies import get_db
from app.repositories import document_repository
from app.schemas.document import DocumentResponse , DocumentCreate , IngestionResponse
from app.services import ingestion , document_pipeline
from app.schemas.document import DocumentUploadResponse


router  = APIRouter()


@router.get("/", response_model = list[DocumentResponse])
def list_documents(db : Session = Depends(get_db),):
    return document_repository.get_documents(db)

@router.get("/id", response_model = DocumentResponse)
def get_document(document_id : int ,db : Session = Depends(get_db), ):
    document =  document_repository.get_document(db , document_id)
    if document is None : 
        raise HTTPException(
            status_code= status.HTTP_404_NOT_FOUND,
            detail = "Dokument wird nicht gefunden."
        )
    return document

@router.post("/", response_model= DocumentResponse,
             status_code= status.HTTP_201_CREATED)
def create_document(document_data : DocumentCreate,
                    db : Session = Depends(get_db)):
    document, chunks_created = document_pipeline.process_document(
            db=db,
            document_data= document_data
        )
    return document

@router.post(
    "/{document_id}/ingest",
    response_model=IngestionResponse,
)
def ingest_document(
    document_id: int,
    db: Session = Depends(get_db),
):
    document = document_repository.get_document(db, document_id)

    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )

    if not document.source_path:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Document has no source path",
        )

    try:
        chunks = ingestion.load_and_splitt_document(document.source_path)

        chunks_created = document_repository.replace_document_chunks(
            db=db,
            document_id=document.id,
            chunks=chunks,
        )

    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    return IngestionResponse(
        document_id=document.id,
        chunks_created=chunks_created,
        status="success",
    )

@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_201_CREATED,
)
def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is required.",
        )
    try:
        content = file.file.read()

        document, chunks_created = document_pipeline.process_uploaded_document(
            db=db,
            filename=file.filename,
            content=content,
        )

        return DocumentUploadResponse(
            id=document.id,
            title=document.title,
            source_type=document.source_type,
            source_path=document.source_path,
            doc_type=document.doc_type,
            metadata=document.metadata_,
            chunks_created=chunks_created,
            status="success")

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc

    finally:
        file.file.close()