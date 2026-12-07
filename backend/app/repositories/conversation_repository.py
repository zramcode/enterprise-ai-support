from app.database.models.conversation import Conversation
from app.database.models.message import Message
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select

def create_conversation(db : Session , user_id : str | None = None):
    conversation = Conversation(user_id = user_id)
    db.add(conversation)
    db.flush()
    return conversation

def get_conversation(db : Session , conversation_id : int):
    statement = (select(Conversation)
                 .options(selectinload(Conversation.messages))
                 .where(Conversation.id == conversation_id))
    return db.execute(statement).scalar()

def get_conversations(db: Session, user_id: str | None = None):
    statement = select(Conversation).order_by(
        Conversation.created_at.desc()
    )

    if user_id is not None:
        statement = statement.where(Conversation.user_id == user_id)

    return db.execute(statement).scalars().all()

def delete_conversation(db: Session, conversation: Conversation):
    db.delete(conversation)
    db.flush()

def create_message(db: Session, conversation_id: int, message_data: dict):
    message = Message(
        conversation_id=conversation_id,
        **message_data,
    )

    db.add(message)
    db.flush()

    return message


def get_messages(db: Session, conversation_id: int):
    statement = (
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.asc(), Message.id.asc())
    )

    return db.execute(statement).scalars().all()

def get_recent_messages(db:Session,
                        conversation_id:int,
                        limit:int = 6):
    statement = (
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.desc(),
            Message.id.desc()).
            limit(limit))
    messages = db.execute(statement).scalars().all()
    return list(reversed(messages))