
import pytest

from app.database.session import SessionLocal
from app.services.rag_service import generate_answer
from app.services import conversation_service


@pytest.fixture
def db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def test_first_question_creates_conversation(db):
    result = generate_answer(
        db=db,
        query="I forgot my VPN password",
        top_k=5,
        conversation_id=None,
    )

    assert result["conversation_id"] is not None
    assert result["query"] == "I forgot my VPN password"
    assert isinstance(result["answer"], str)
    assert len(result["answer"]) > 0


def test_user_and_assistant_messages_are_saved(db):
    result = generate_answer(
        db=db,
        query="I forgot my VPN password",
        top_k=5,
        conversation_id=None,
    )

    conversation = conversation_service.get_conversation(
        db=db,
        conversation_id=result["conversation_id"],
    )

    assert len(conversation.messages) >= 2

    assert conversation.messages[-2].role == "user"
    assert conversation.messages[-2].content == "I forgot my VPN password"

    assert conversation.messages[-1].role == "assistant"
    assert conversation.messages[-1].content == result["answer"]


def test_follow_up_question_uses_same_conversation(db):
    first_result = generate_answer(
        db=db,
        query="I forgot my VPN password",
        top_k=5,
        conversation_id=None,
    )

    conversation_id = first_result["conversation_id"]

    second_result = generate_answer(
        db=db,
        query="Where can I reset it?",
        top_k=5,
        conversation_id=conversation_id,
    )

    assert second_result["conversation_id"] == conversation_id
    assert second_result["query"] == "Where can I reset it?"


def test_follow_up_message_is_saved(db):
    first_result = generate_answer(
        db=db,
        query="I forgot my VPN password",
        top_k=5,
        conversation_id=None,
    )

    conversation_id = first_result["conversation_id"]

    second_result = generate_answer(
        db=db,
        query="Where can I reset it?",
        top_k=5,
        conversation_id=conversation_id,
    )

    conversation = conversation_service.get_conversation(
        db=db,
        conversation_id=conversation_id,
    )

    messages = conversation.messages

    assert len(messages) >= 4

    assert messages[-2].role == "user"
    assert messages[-2].content == "Where can I reset it?"

    assert messages[-1].role == "assistant"
    assert messages[-1].content == second_result["answer"]


def test_follow_up_does_not_create_new_conversation(db):
    first_result = generate_answer(
        db=db,
        query="I forgot my VPN password",
        top_k=5,
        conversation_id=None,
    )

    conversation_id = first_result["conversation_id"]

    generate_answer(
        db=db,
        query="Where can I reset it?",
        top_k=5,
        conversation_id=conversation_id,
    )

    conversations = conversation_service.list_conversations(db)

    matching_conversations = [
        item for item in conversations
        if item.id == conversation_id
    ]

    assert len(matching_conversations) == 1


def test_invalid_conversation_id_raises_error(db):
    with pytest.raises(LookupError):
        generate_answer(
            db=db,
            query="Where can I reset it?",
            top_k=5,
            conversation_id=-1,
        )


def test_different_conversations_have_separate_histories(db):
    first_result = generate_answer(
        db=db,
        query="I forgot my VPN password",
        top_k=5,
        conversation_id=None,
    )

    second_result = generate_answer(
        db=db,
        query="How do I access the printer?",
        top_k=5,
        conversation_id=None,
    )

    assert first_result["conversation_id"] != second_result["conversation_id"]

    first_conversation = conversation_service.get_conversation(
        db=db,
        conversation_id=first_result["conversation_id"],
    )

    second_conversation = conversation_service.get_conversation(
        db=db,
        conversation_id=second_result["conversation_id"],
    )

    first_messages = [message.content for message in first_conversation.messages]
    second_messages = [message.content for message in second_conversation.messages]

    assert "How do I access the printer?" not in first_messages
    assert "I forgot my VPN password" not in second_messages
