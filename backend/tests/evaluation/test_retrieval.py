import pytest
from app.ai.retrieval.retrieval import retrieve_relevant_chunks
from .dataset import EVALUATION_DATASET
from app.database.session import SessionLocal

@pytest.fixture
def db():
    session = SessionLocal()

    try:
        yield session
    finally:
        session.close()


@pytest.mark.parametrize(
    "case",
    [
        case
        for case in EVALUATION_DATASET
        if case["should_answer"]
    ],
    ids=lambda case: case["id"],
)
def test_relevant_document_is_retrieved(db, case):
    results = retrieve_relevant_chunks(
        db=db,
        query=case["question"],
        top_k=5,
    )
    print(f"Retrieved {len(results)} chunks for question: {case['question']}")
    assert results, (
        f"No relevant chunks retrieved for: {case['question']}"
    )

    retrieved_content = "\n".join(
        result["content"] for result in results
    ).lower()

    if case["id"] == "vpn_001":
        assert "password reset portal" in retrieved_content

    elif case["id"] == "vpn_002":
        assert "verify your username and password" in retrieved_content

def test_unrelated_question_returns_no_results(db):
    unrelated_case = next(
        case for case in EVALUATION_DATASET if case["id"] == "vpn_003"
    )
    results = retrieve_relevant_chunks(
        db=db,
        query=unrelated_case["question"],
        top_k=5,
    )
    print(f"Retrieved {len(results)} chunks for question: {unrelated_case['question']}")
    assert not results, (
        f"Expected no relevant chunks for unrelated question: {unrelated_case['question']}"
    )
def test_unsupported_detail(db):
    unsupported_detail_case = next(
        case for case in EVALUATION_DATASET if case["id"] == "vpn_004" 
    )
    results = retrieve_relevant_chunks(
        db=db,
        query=unsupported_detail_case["question"],
        top_k=5,
    )
    print(f"Retrieved {len(results)} chunks for question: {unsupported_detail_case['question']}")
    assert not results, (
        f"Expected no relevant chunks for unsupported detail question: {unsupported_detail_case['question']}"
    )