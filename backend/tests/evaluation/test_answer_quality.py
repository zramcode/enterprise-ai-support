import pytest
from app.database.session import SessionLocal
from .dataset import ANSWER_EVALUATION_DATASET
from app.services.rag_service import generate_answer

@pytest.fixture
def db():
    session = SessionLocal()

    try:
        yield session
    finally:
        session.close()
@pytest.mark.parametrize(
        "case",
        ANSWER_EVALUATION_DATASET,
        ids = lambda case: case["id"] )


def test_answer_quality(db, case):
    result = generate_answer(
        db=db,
        query=case["question"],
        top_k=5,
        conversation_id = None,
    )
    answer = result["answer"].lower()

    if case["should_answer"]:

        assert result["total_sources"] > 0, (
            f"No sources found for: {case['question']}"
        )

        for fact in case["expected_facts"]:
           acceptable = case.get("acceptable_answers", [])

           assert (
            fact.lower() in answer
                     or any(item.lower() in answer for item in acceptable)
            ), (
              f"Expected information not found in answer: {answer}"
            )

        for forbidden in case["forbidden_facts"]:
            assert forbidden.lower() not in answer, (
                f"Unsupported information detected: {forbidden}"
            )

    else:

        assert result["total_sources"] == 0, (
            f"Expected no sources for: {case['question']}"
        )

        assert (
            "couldn't find" in answer
            or "could not find" in answer
        ), f"Expected fallback answer, got: {answer}"

