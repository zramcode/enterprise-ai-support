from app.database.base import Base
from sqlalchemy.orm import Mapped , mapped_column, relationship
from sqlalchemy import String, DateTime, Text, func, text
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
from app.database.models.document_chunk import DocumentChunk
from typing import Any

class Document(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(primary_key=True)

    title : Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="manual",)
    source_path: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    source_type: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )
    doc_type: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )
    metadata_: Mapped[dict[str, Any]] = mapped_column(
            "metadata",
            JSONB,
            nullable=False,
            default=dict,
            server_default=text("'{}'::jsonb"),
        )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    chunks: Mapped[list["DocumentChunk"]] = relationship(
        back_populates="document",
        cascade="all, delete-orphan",
    )

'''
Document Metadata	Chunk Metadata
department	         page
author	             section
doc_type	         content_type
language	         table_title
access_level        columns
fiscal_year     	row_range
tags	            chunking_strategy
'''