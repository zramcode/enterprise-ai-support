from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field
from typing import Any


class DocumentCreate(BaseModel):
    title : str = Field(min_length=1, max_length=255)
    source_path : str | None = None
    source_type: str = Field(default="manual", max_length=50)
    doc_type : str | None = None
    metadata: dict[str, Any] = Field(
            default_factory=dict,
            validation_alias="metadata_"
        )


class DocumentResponse(BaseModel):
    id: int
    title: str
    source_type: str
    source_path: str | None
    doc_type: str | None
    metadata: dict[str, Any] = Field(
        default_factory=dict,
        validation_alias="metadata_"
    )

    model_config = ConfigDict(from_attributes=True)

class IngestionResponse(BaseModel):
    document_id:int
    status : str
    chunks_created : int

class DocumentUploadResponse(DocumentResponse):
    chunks_created: int
    status: str

