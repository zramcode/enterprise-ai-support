from sqlalchemy.orm import Session
from app.config import settings
from app.repositories import document_repository
from app.services.embedding import generate_embeddings


def retrieve_relevant_chunks(
    db: Session,
    query: str,
    top_k: int = 5,
) -> list[dict]:

    if not query.strip():
        raise ValueError("Search query cannot be empty.")

    if top_k < 1:
        raise ValueError("top_k must be greater than zero.")

    # 1. Generate query embedding
    query_embeddings = generate_embeddings([query])

    query_embedding = query_embeddings[0]

    # 2. Search similar chunks in database
    results = document_repository.search_similar_chunks(
        db=db,
        query_embedding=query_embedding,
        model_name=settings.EMBEDDING_MODEL,
        limit=top_k,
    )

    # 3. Format results
    retrieved_chunks = []
    for chunk, distance in results:
        similarity = 1 - float(distance)
        if similarity < settings.RETRIEVAL_SIMILARITY_THRESHOLD:
            continue
        retrieved_chunks.append({
            "chunk_id": chunk.id,
            "document_id": chunk.document_id,
            "chunk_index": chunk.chunk_index,
            "document_title": chunk.document.title,
            "section_title": chunk.section_title,
            "content": chunk.content,
            "distance": float(distance),
            "similarity": 1 - float(distance),
        })

    return retrieved_chunks