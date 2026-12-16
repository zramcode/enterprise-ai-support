from .condenser import condense_question
from .router import llm_classify, rule_based_classify
from .types import LLMClient, Turn, TurnType


def process_turn(
    history: list[Turn],
    current_question: str,
    llm_client: LLMClient,
) -> dict:
    turn_type = rule_based_classify(current_question)
    if turn_type is None:
        decision = llm_classify(current_question, history, llm_client)
        turn_type = decision.turn_type
        needs_retrieval = decision.needs_retrieval
    else:
        needs_retrieval = turn_type is not TurnType.SMALL_TALK

    standalone_query = current_question
    if needs_retrieval:
        standalone_query = condense_question(
            history=history,
            current_question=current_question,
            llm_client=llm_client,
        )

    return {
        "turn_type": turn_type,
        "standalone_query": standalone_query,
        "needs_retrieval": needs_retrieval,
    }
