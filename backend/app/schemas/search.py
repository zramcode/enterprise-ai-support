from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    query: str = Field(min_length=1)
    top_k: int = Field(default=5, ge=1, le=20)


class RetrievedChunk(BaseModel):
    chunk_id: int
    document_id: int
    chunk_index: int
    content: str
    distance: float
    similarity: float


class SearchResponse(BaseModel):
    query: str
    results: list[RetrievedChunk]
    total_results: int