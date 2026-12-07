from datetime import datetime
from sqlalchemy import func, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column , relationship
from app.database.models.message import Message
from app.database.base import Base

class Conversation(Base):
    __tablename__ = "conversations"

    id : Mapped[int] = mapped_column(primary_key=True, 
                                     index = True)
    user_id : Mapped[str | None] = mapped_column(String(255), 
                                                 nullable = True, 
                                                 index = True
                                                 )
    created_at : Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
         )
    messages: Mapped[list["Message"]] = relationship(
        "Message",
        back_populates="conversation",
        cascade="all, delete-orphan",
        passive_deletes=True,
         )