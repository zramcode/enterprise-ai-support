from conversational_intelligence import (
    Turn,
    TurnType,
    condense_question,
    llm_classify,
    process_turn,
    rule_based_classify,
)


class FakeLLM:
    def __init__(self, *responses: str):
        self.responses = iter(responses)
        self.prompts: list[tuple[str, str]] = []

    def generate_response(self, system_prompt: str, user_prompt: str) -> str:
        self.prompts.append((system_prompt, user_prompt))
        return next(self.responses)


def test_rule_based_classifies_short_english_and_farsi_small_talk():
    assert rule_based_classify("Hello!") is TurnType.SMALL_TALK
    assert rule_based_classify("ممنون") is TurnType.SMALL_TALK
    assert rule_based_classify("salam aleik") is TurnType.SMALL_TALK
    assert rule_based_classify("Hi, can you help me reset my password?") is None


def test_unparseable_llm_classification_safely_retrieves():
    decision = llm_classify(
        message="Could you explain that?",
        history=[Turn(role="assistant", content="The VPN uses SSO.")],
        llm_client=FakeLLM("uncertain"),
    )

    assert decision.turn_type is TurnType.NEW_QUESTION
    assert decision.needs_retrieval is True


def test_small_talk_pipeline_skips_llm_and_retrieval():
    llm = FakeLLM()

    result = process_turn([], "Thanks!", llm)

    assert result == {
        "turn_type": TurnType.SMALL_TALK,
        "standalone_query": "Thanks!",
        "needs_retrieval": False,
    }
    assert llm.prompts == []


def test_uncertain_classification_defaults_to_retrieval_and_condenses():
    llm = FakeLLM("uncertain", "Where can I reset my VPN password?")

    result = process_turn(
        [Turn(role="user", content="I forgot my VPN password.")],
        "Where can I reset it?",
        llm,
    )

    assert result == {
        "turn_type": TurnType.NEW_QUESTION,
        "standalone_query": "Where can I reset my VPN password?",
        "needs_retrieval": True,
    }


def test_condensation_returns_original_question_if_llm_fails():
    class FailingLLM:
        def generate_response(self, system_prompt: str, user_prompt: str) -> str:
            raise RuntimeError("LLM unavailable")

    question = "Where can I reset it?"
    result = condense_question(
        history=[Turn(role="user", content="I forgot my VPN password.")],
        current_question=question,
        llm_client=FailingLLM(),
    )

    assert result == question
