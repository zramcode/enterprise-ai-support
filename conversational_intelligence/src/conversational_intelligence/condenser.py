from .types import LLMClient, Turn

SYSTEM_PROMPT = """
You are a query rewriting assistant.

Your only task is to rewrite the latest user question
as a standalone search query using conversation history.

Rules:
1. Do not answer the question.
2. Do not provide explanations.
3. Do not generate fallback messages.
4. Preserve the user's original intent.
5. Resolve references using conversation history.
6. If the question is already standalone, return it unchanged.
7. Return only one standalone question.
"""


def condense_question(
    history: list[Turn],
    current_question: str,
    llm_client: LLMClient,
) -> str:
    if not history:
        return current_question

    formatted_history = "\n".join(
        f"{turn.role}: {turn.content}" for turn in history
    )
    user_prompt = f"""
Conversation history:
{formatted_history}
Latest user question:
{current_question}
Rewrite the latest user question as a standalone question.
Return only the rewritten question.
"""
    try:
        rewritten_question = llm_client.generate_response(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=user_prompt,
        ).strip()
        return rewritten_question or current_question
    except Exception:
        return current_question
