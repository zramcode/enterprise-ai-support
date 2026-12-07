
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB
from app.database.base import Base

from typing import TYPE_CHECKING, Any
if TYPE_CHECKING : 
    from app.database.models.conversation import Conversation
    
class Message(Base):
    __tablename__ = "messages"

    id : Mapped[int] = mapped_column(primary_key=True, 
                                     index=True
                                     )
    conversation_id : Mapped[int] = mapped_column(
                                               ForeignKey("conversations.id", ondelete="CASCADE"),
                                                nullable=False,
                                                index=True,
                                             )
    role : Mapped[str] = mapped_column(
                                        String(20), 
                                        nullable=False
                                      )  # user / assistant / system
    content : Mapped[str] = mapped_column(
                                        Text, 
                                        nullable=False
                                        )
    created_at : Mapped[datetime] = mapped_column(
                                                    DateTime(timezone=True), 
                                                    server_default=func.now(), 
                                                    nullable=False
                                                    )
    source_chunk_ids : Mapped[list[int] | None] = mapped_column(
                                                                JSONB, 
                                                                nullable=True
                                                                )  # JSONB field to store source chunk IDs

    conversation: Mapped["Conversation"] = relationship(
                                                        "Conversation",
                                                        back_populates="messages",
                                                        )