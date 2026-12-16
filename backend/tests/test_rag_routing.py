from types import SimpleNamespace

import pytest

from app.ai.llm.ollama_client import ollama_client
from app.repositories import conversation_repository
from app.services import conversation_service
from app.services import rag_service


def test_small_talk_does_not_create_or_save_conversation(monkeypatch):
    monkeypatch.setattr(
        conversation_service,
        "create_conversation",
        lambda **kwargs: pytest.fail("small talk must not create a conversation"),
    )
    monkeypatch.setattr(
        conversation_service,
        "add_message",
        lambda **kwargs: pytest.fail("small talk must not save messages"),
    )
    monkeypatch.setattr(
        ollama_client,
        "generate_response",
        lambda **kwargs: "Hello!",
    )

    def fail_if_retrieved(**kwargs):
        raise AssertionError("small talk should not trigger retrieval")

    monkeypatch.setattr(
        rag_service,
        "retrieve_relevant_chunks",
        fail_if_retrieved,
    )

    result = rag_service.generate_answer(db=object(), query="Hi!")

    assert result["conversation_id"] is None
    assert result["answer"] == "Hello!"
    assert result["sources"] == []


def test_small_talk_in_existing_conversation_does_not_save_messages(monkeypatch):
    conversation = SimpleNamespace(id=42)
    monkeypatch.setattr(
        conversation_service,
        "get_conversation",
        lambda **kwargs: conversation,
    )
    monkeypatch.setattr(
        conversation_repository,
        "get_recent_messages",
        lambda **kwargs: [],
    )
    monkeypatch.setattr(
        conversation_service,
        "add_message",
        lambda **kwargs: pytest.fail("small talk must not save messages"),
    )
    monkeypatch.setattr(
        rag_service,
        "process_turn",
        lambda **kwargs: {
            "turn_type": rag_service.TurnType.SMALL_TALK,
            "standalone_query": kwargs["current_question"],
            "needs_retrieval": False,
        },
    )
    monkeypatch.setattr(
        ollama_client,
        "generate_response",
        lambda **kwargs: "Hello!",
    )

    result = rag_service.generate_answer(
        db=object(),
        query="Hi!",
        conversation_id=42,
    )

    assert result["conversation_id"] == 42
    assert result["answer"] == "Hello!"


def test_null_query_is_rejected_before_conversation_or_pipeline(monkeypatch):
    def fail_if_called(**kwargs):
        raise AssertionError("invalid query must not reach conversation handling")

    monkeypatch.setattr(
        conversation_service,
        "create_conversation",
        fail_if_called,
    )
    monkeypatch.setattr(rag_service, "process_turn", fail_if_called)

    with pytest.raises(ValueError, match="Question cannot be empty"):
        rag_service.generate_answer(db=object(), query=None)


def test_null_history_messages_are_excluded_before_pipeline(monkeypatch):
    conversation = SimpleNamespace(id=42)
    history_messages = [
        None,
        SimpleNamespace(role="user", content=None),
        SimpleNamespace(role="assistant", content="Hello"),
    ]
    captured = {}

    monkeypatch.setattr(
        conversation_service,
        "get_conversation",
        lambda **kwargs: conversation,
    )
    monkeypatch.setattr(
        conversation_repository,
        "get_recent_messages",
        lambda **kwargs: history_messages,
    )
    monkeypatch.setattr(
        conversation_service,
        "add_message",
        lambda **kwargs: None,
    )

    def capture_pipeline(**kwargs):
        captured.update(kwargs)
        return {
            "turn_type": None,
            "standalone_query": kwargs["current_question"],
            "needs_retrieval": False,
        }

    monkeypatch.setattr(rag_service, "process_turn", capture_pipeline)
    monkeypatch.setattr(
        ollama_client,
        "generate_response",
        lambda **kwargs: "Hi!",
    )

    rag_service.generate_answer(
        db=object(),
        query="Hi",
        conversation_id=42,
    )

    assert captured["history"] == [
        rag_service.Turn(role="assistant", content="Hello")
    ]
