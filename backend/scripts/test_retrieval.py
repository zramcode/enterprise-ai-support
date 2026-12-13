from app.database.session import SessionLocal
from app.ai.retrieval.retrieval import retrieve_relevant_chunks
from app.config import settings

db = SessionLocal()

try:
    results = retrieve_relevant_chunks(
        db=db,
        query="How work VPN?",
        top_k=settings.RETRIEVAL_TOP_K,
    )

    for result in results:
        print("\n----------------------")
        print("Chunk ID:", result["chunk_id"])
        print("Distance:", result["distance"])
        print("Similarity:", result["similarity"])
        print("Content:", result["content"])

finally:
    db.close()