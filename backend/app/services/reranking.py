

from sentence_transformers import CrossEncoder
from app.config import settings
_model = None


def _get_model():
    global _model
    if _model is None:
        #_model = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2", max_length=256, device="cpu")  # 2.5 s loaded
        _model = CrossEncoder("cross-encoder/ms-marco-TinyBERT-L-2-v2", max_length=256, device="cpu")  # 2.4 s loaded
    return _model


def rerank_chunks(
    query: str,
    chunks: list[dict],
    top_k: int = settings.RETRIEVAL_TOP_K,
) -> list[dict]:
    
    if not chunks:
        return []
   
    model = _get_model()
    pairs = [(query, chunk["content"]) for chunk in chunks]
    
    scores = model.predict(pairs)
    
    for chunk, score in zip(chunks, scores):
        chunk["rerank_score"] = float(score)
    
    reranked = sorted(chunks, key=lambda c: c["rerank_score"], reverse=True)
    
    return reranked[:top_k]