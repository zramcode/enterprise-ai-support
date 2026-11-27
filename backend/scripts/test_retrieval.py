from app.database.session import SessionLocal
from app.ai.retrieval.retrieval import retrieve_relevant_chunks


db = SessionLocal()

try:
    results = retrieve_relevant_chunks(
        db=db,
        query="How can I learn Python?",
        top_k=5,
    )

    for result in results:
        print("\n----------------------")
        print("Chunk ID:", result["chunk_id"])
        print("Distance:", result["distance"])
        print("Similarity:", result["similarity"])
        print("Content:", result["content"])

finally:
    db.close()