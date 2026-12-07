import pytest
from app.database.session import SessionLocal
from app.services import conversation_service

@pytest.fixture
def db():
    session = SessionLocal()

    try:
        yield session
    finally:
        session.close()
def test_conversation(db):
    conversation = conversation_service.create_conversation(db)

    assert conversation.id is not None
    assert conversation.created_at is not None

def test_get_conversation(db):
    conversation = conversation_service.create_conversation(db)

    result = conversation_service.get_conversation(
        db=db,
        conversation_id=conversation.id,
    )

    assert result is not None
    assert result.id == conversation.id

def test_get_nonexistent_conversation(db):
    with pytest.raises(LookupError):
        conversation_service.get_conversation(
            db=db,
            conversation_id=-1,
        )

def test_list_conversations(db):
    conversation = conversation_service.create_conversation(db)

    results = conversation_service.list_conversations(db)

    assert any(item.id == conversation.id for item in results)

def test_add_message(db):
    conversation = conversation_service.create_conversation(db)

    message = conversation_service.add_message(
        db=db,
        conversation=conversation,
        role="user",
        content="I cannot connect to VPN.",
    )
    assert message.id is not None
    assert message.conversation_id == conversation.id
    assert message.role == "user"
    assert message.content == "I cannot connect to VPN."

def test_add_message_to_nonexistent_conversation(db):
    with pytest.raises(LookupError):
        conversation_service.add_message(
            db=db,
            conversation=None,
            role="user",
            content="Hello",
        )
def test_add_message_with_invalid_role(db):
    conversation = conversation_service.create_conversation(db)

    with pytest.raises(ValueError):
        conversation_service.add_message(
            db=db,
            conversation=conversation,
            role="invalid_role",
            content="Hello",
        )

def test_get_conversation_includes_messages(db):
    conversation = conversation_service.create_conversation(db)

    conversation_service.add_message(
        db=db,
        conversation=conversation,
        role="user",
        content="VPN is not working.",
    )
    conversation_service.add_message(
        db=db,
        conversation=conversation,
        role="assistant",
        content="Please check your VPN credentials.",
    )

    result = conversation_service.get_conversation(
        db=db,
        conversation_id=conversation.id,
    )
    assert len(result.messages) >= 2
    assert result.messages[-2].role == "user"
    assert result.messages[-1].role == "assistant"

def test_delete_conversation(db):
    conversation = conversation_service.create_conversation(db)
    conversation_id = conversation.id

    conversation_service.add_message(
        db=db,
        conversation=conversation,
        role="user",
        content="Test message",
    )

    conversation_service.delete_conversation(
        db=db,
        conversation_id=conversation_id,
    )

    with pytest.raises(LookupError):
        conversation_service.get_conversation(
            db=db,
            conversation_id=conversation_id,
        )


   