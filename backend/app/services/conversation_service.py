
from sqlalchemy.orm import Session

from app.repositories import conversation_repository


ALLOWED_ROLES = {"user", "assistant", "system"}


def create_conversation(db: Session, user_id: str | None = None):
    try:
        conversation = conversation_repository.create_conversation(
            db=db,
            user_id=user_id,
        )
        db.commit()
        db.refresh(conversation)

        return conversation

    except Exception:
        db.rollback()
        raise


def get_conversation(db: Session, conversation_id: int):
    conversation = conversation_repository.get_conversation(
        db=db,
        conversation_id=conversation_id,
    )

    if conversation is None:
        raise LookupError(
            f"Conversation with id {conversation_id} not found."
        )

    return conversation


def list_conversations(db: Session, user_id: str | None = None):
    return conversation_repository.get_conversations(
        db=db,
        user_id=user_id,
    )


def add_message(
    db: Session,
    conversation: object,
    role: str,
    content: str,
    source_chunk_ids: list[int] | None = None,
):

    if conversation is None:
        raise LookupError("Conversation not found.")
    
    if conversation.id is None or conversation.id < 0:
        raise LookupError("Invalid conversation.")
    
    if role not in ALLOWED_ROLES:
        raise ValueError("Invalid message role.")

    if not content.strip():
        raise ValueError("Message content cannot be empty.")

    message_data = {
        "role": role,
        "content": content,
        "source_chunk_ids": source_chunk_ids,
    }

    try:
        message = conversation_repository.create_message(
            db=db,
            conversation_id=conversation.id,
            message_data=message_data,
        )

        db.commit()
        db.refresh(message)

        return message

    except Exception:
        db.rollback()
        raise


def delete_conversation(db: Session, conversation_id: int):
    conversation = get_conversation(db, conversation_id)

    try:
        conversation_repository.delete_conversation(
            db=db,
            conversation=conversation,
        )

        db.commit()

    except Exception:
        db.rollback()
        raise

    return True
