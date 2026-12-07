from app.services import conversation_service
from app.repositories import conversation_repository
from sqlalchemy.orm import Session
from app.ai.llm.ollama_client import ollama_client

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

def condense_question(db: Session,
                      conversation_id: int,
                      current_question: str) -> str:
    messages = conversation_repository.get_recent_messages(
        db=db,
        conversation_id=conversation_id,
        limit=6,
    )
    history = "/n".join(f"{msg.content}" for msg in messages if msg.role == "user")
    history = history.strip()
    if not history:
            return current_question
    history = f"{history}\n{current_question}"

    return history 


def condense_question_with_llm(db: Session,
                      conversation_id: int,
                      current_question : str) -> str:
    
    messages = conversation_repository.get_recent_messages(
        db=db,
        conversation_id=conversation_id,
        limit=6,
    )
    if not messages:
        return current_question

    history = "/n".join(f"{msg.role}: {msg.content}" for msg in messages)

    user_prompt = f"""
Conversation history:
{history}
Latest user question:
{current_question}
Rewrite the latest user question as a standalone question.
Return only the rewritten question.
"""
    try:
        rewritten_question = ollama_client.generate_response(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=user_prompt,
        )

        rewritten_question = rewritten_question.strip()

        if not rewritten_question:
            return current_question

        return rewritten_question

    except Exception:
        # Keep the RAG pipeline available if rewriting fails.
        return current_question