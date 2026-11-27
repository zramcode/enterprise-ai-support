from app.database.base import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime, Text, text, Integer, String , func, UniqueConstraint
from pgvector.sqlalchemy import Vector
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSONB

from typing import TYPE_CHECKING, Any
if TYPE_CHECKING : from app.database.models.document import Document

class DocumentChunk(Base) :
    __tablename__ = "document_chunks"

    __table_args__ = (
        UniqueConstraint(
            "document_id",
            "chunk_index",
            name="uq_document_chunk_index",
        ),
    )
    
    id: Mapped[int] = mapped_column(primary_key=True)
    document_id : Mapped[int] = mapped_column(
                                               ForeignKey("documents.id", ondelete="CASCADE"),
                                               nullable= False
                                             )
    chunk_index: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    content_type: Mapped[str] = mapped_column(
            String(100),
            nullable=True,
        )
    page_number :Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )
    section_title : Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    metadata_: Mapped[dict[str, Any]] = mapped_column(
        "metadata",
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )
    embedding : Mapped[list[float] | None] = mapped_column(
        Vector(768),
        nullable= True
    )
    embedding_model : Mapped[str] = mapped_column(
        String,
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
            DateTime(timezone=True),
            server_default=func.now(),
        )
    document : Mapped["Document"] = relationship(back_populates= "chunks")