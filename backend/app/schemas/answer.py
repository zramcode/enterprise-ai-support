
from pydantic import BaseModel, Field


class AnswerRequest(BaseModel):
    query: str = Field(min_length=1)
    conversation_id: int | None = None
    top_k: int = Field(default=5, ge=1, le=10)


class AnswerSource(BaseModel):
    chunk_id: int
    document_id: int
    chunk_index: int
    document_title: str
    section_title: str | None = None
    similarity: float


class AnswerResponse(BaseModel):
    conversation_id: int | None
    query: str
    answer: str
    sources: list[AnswerSource]
    total_sources: int
