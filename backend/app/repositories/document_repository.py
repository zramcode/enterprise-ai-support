from sqlalchemy import select, delete, or_
from sqlalchemy.orm import Session,joinedload


from app.database.models import Document , DocumentChunk
from app.schemas.document import DocumentCreate


def create_document(
    db: Session,
    document_data: DocumentCreate,
) -> Document:

    document = document = Document(
    title=document_data.title,
    source_type=document_data.source_type,
    source_path=document_data.source_path,
    doc_type=document_data.doc_type,
    metadata_=document_data.metadata,
    )

    db.add(document)
    db.flush()
   
    return document


def get_document(
    db: Session,
    document_id: int,
) -> Document | None:

    statement = select(Document).where(
        Document.id == document_id
    )

    return db.scalar(statement)


def get_documents(
    db: Session,
) -> list[Document]:

    statement = (
        select(Document)
        .order_by(Document.created_at.desc())
    )

    return list(db.scalars(statement).all())

def delete_document(db, document: Document) -> None:
       db.delete(document)
       db.flush()


def replace_document_chunks(db: Session, document_id: int,chunks : list[str] , embeddings : list[list[float]], model_name : str) -> int:
    """
    Replace all existing chunks for a document.
    Returns the number of newly created chunks.
    """
    db.execute(
             delete(DocumentChunk).where(DocumentChunk.document_id == document_id)
         )

    new_chunks = []

    for chunk_index, (chunk, embedding) in enumerate(
        zip(chunks, embeddings)
    ):
        new_chunks.append(
            DocumentChunk(
            document_id=document_id,
            chunk_index=chunk_index,
            content=chunk["content"],
            content_type="text",
            page_number=chunk.get("page_number"),
            section_title=chunk.get("section_title"),
            metadata_={
                **chunk.get("metadata", {}),
                "chunking_strategy": "structure_aware",
            },
            embedding=embedding,
            embedding_model=model_name,
            )
        )

    db.add_all(new_chunks)     
    db.flush()
    return len(new_chunks)



def get_chunks_pending_embedding(db: Session, document_id: int, model_name: str)-> list[DocumentChunk]:
    """
    Return chunks that do not have an embedding
    or were embedded using a different model.
    """
    statement = select(DocumentChunk).where(DocumentChunk.document_id == document_id, or_(
                DocumentChunk.embedding.is_(None),
                DocumentChunk.embedding_model != model_name,
            )).order_by(DocumentChunk.chunk_index)
    return list(db.scalars(statement).all())

def save_chunk_embeddings(db: Session, chunks : list[DocumentChunk], embeddings : list[list[float]] ,model_name: str)-> None:
    """
    Save generated embeddings for chunks.
    """
    if len(chunks) != len(embeddings):
        raise ValueError("Chunks and embeddings count do not match")

    
    for chunk, embedding in zip(chunks, embeddings):
            chunk.embedding = embedding
            chunk.embedding_model = model_name

    db.flush()


def search_similar_chunks( db: Session,
    query_embedding: list[float],
    model_name: str,
    limit: int = 5,):
    """
    Find the most similar chunks using cosine distance.    
    """
    distance = DocumentChunk.embedding.cosine_distance(
        query_embedding
    )
    statement = (
        select(DocumentChunk, distance.label("distance"))
        .options(joinedload(DocumentChunk.document))
        .where(
            DocumentChunk.embedding.is_not(None),
            DocumentChunk.embedding_model == model_name,
        )
        .order_by(distance.asc())
        .limit(limit)
    )
    #در Cosine Distance، عدد کمتر یعنی شباهت بیشتر. فعلاً جستجوی دقیق انجام می‌دهیم و بعداً در صورت نیاز HNSW Index را اضافه می‌کنیم.
    return db.execute(statement).all()