from app.config import settings
from urllib.request import Request, urlopen
from urllib.error import HTTPError,URLError
import json
from sqlalchemy.orm import Session

from app.repositories import document_repository


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """
    Generate embeddings for a list of texts using Ollama.
    """

    if not texts :
        return []
    
    url = f"{settings.OLLAMA_BASE_URL.rstrip('/')}/api/embed"

    payload = {
        "model" : settings.EMBEDDING_MODEL,
        "input" : texts,}

    request = Request(
        url= url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}, 
        method= "POST"

    )

    try:
        with urlopen(request, timeout = 120) as response:
            result = json.loads(response.read().decode('utf-8'))
    except HTTPError as exc:
        error_details = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"Ollama API error ({exc.code}): {error_details}"
        ) from exc
    except URLError as exc:
        raise RuntimeError(
            f"Could not connect to Ollama: {exc.reason}"
        ) from exc

    embeddings = result.get("embeddings")
    if embeddings is None or len(embeddings) != len(texts):
        raise RuntimeError(
            "Ollama returned an unexpected number of embeddings"
        )
    for embedding in embeddings:
        if len(embedding) != settings.EMBEDDING_DIMENSIONS:
            raise RuntimeError(
                f"Expected {settings.EMBEDDING_DIMENSIONS} dimensions, "
                f"received {len(embedding)}"
            )

    return embeddings



def embed_document_chunks(
    db: Session,
    document_id: int,
) -> dict[str, int]:
    """
    Generate and save embeddings for all pending chunks
    belonging to a document.
    """

    model_name = settings.EMBEDDING_MODEL

    chunks = document_repository.get_chunks_pending_embedding(
        db=db,
        document_id=document_id,
        model_name=model_name,
    )

    total_chunks = len(chunks)

    if total_chunks == 0:
        return {
            "chunks_embedded": 0,
            "chunks_skipped": 0,
        }

    batch_size = settings.EMBEDDING_BATCH_SIZE
    embedded_count = 0

    for start in range(0, total_chunks, batch_size):
        batch = chunks[start:start + batch_size]

        texts = [chunk.content for chunk in batch]

        embeddings = generate_embeddings(texts)

        document_repository.save_chunk_embeddings(
            db=db,
            chunks=batch,
            embeddings=embeddings,
            model_name=model_name,
        )

        embedded_count += len(batch)

    return {
        "chunks_embedded": embedded_count,
        "chunks_skipped": 0,
    }
