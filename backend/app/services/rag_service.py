from sqlalchemy.orm import Session
from app.config import settings
from app.ai.retrieval.retrieval import retrieve_relevant_chunks
from app.ai.llm.ollama_client import ollama_client
from app.repositories import conversation_repository
from app.services import conversation_service
from app.services.context_builder import build_context
from conversational_intelligence import Turn, TurnType, process_turn

SYSTEM_PROMPT = """
You are an IT support assistant.
Copy the relevant instructions from the documentation. Do not add anything that is not written in it.
Keep the answer to 1-3 short sentences.
Reply in the same language as the question."""

SMALL_TALK_SYSTEM_PROMPT = """
You are a friendly IT support assistant.
Respond briefly and naturally to greetings, thanks, and acknowledgments.
Reply in the same language as the user's message."""


def generate_answer(
    db: Session,
    query: str,
    top_k: int = settings.RETRIEVAL_TOP_K,
    conversation_id: int | None = None,
) -> dict:
    sources = []
    chunk_ids = []
    if query is None or not query.strip():
        raise ValueError("Question cannot be empty.")

    if conversation_id is None:
        conversation = None
        history = []
    else:
        conversation = conversation_service.get_conversation(
            db=db,
            conversation_id=conversation_id,
        )
        messages = conversation_repository.get_recent_messages(
            db=db,
            conversation_id=conversation.id,
            limit=6,
        )
 
        history = [
            Turn(role=message.role, content=message.content)
            for message in messages
            if message is not None and message.content is not None
        ]

    turn = process_turn(
        history=history,
        current_question=query,
        llm_client=ollama_client,
    )
    condensed_query = turn["standalone_query"]

    if turn["turn_type"] is TurnType.SMALL_TALK:
        answer = ollama_client.generate_response(
            system_prompt=SMALL_TALK_SYSTEM_PROMPT,
            user_prompt=query,
        )
        return {
            "conversation_id": conversation_id,
            "query": query,
            "answer": answer,
            "sources": sources,
            "total_sources": 0,
        }

    if conversation is None:
        conversation = conversation_service.create_conversation(db=db)
        conversation_id = conversation.id

    # Save the original user question.
    conversation_service.add_message(
        db=db,
        conversation=conversation,
        role="user",
        content=query,
    )

    if not turn["needs_retrieval"]:
        answer = ollama_client.generate_response(
            system_prompt=SMALL_TALK_SYSTEM_PROMPT,
            user_prompt=query,
        )
    else:
        retrieved_chunks = retrieve_relevant_chunks(
            db=db,
            query=condensed_query,
            top_k=top_k,
        )

        if not retrieved_chunks:
            answer = (
                "I couldn't find an answer "
                "in the available documentation."
            )
        else:
            context, used_chunks = build_context(retrieved_chunks)
            if not used_chunks:
                answer = "I couldn't find an answer in the available documentation."
            else:
                context_parts = []
                for chunk in used_chunks:
                    context_parts.append(
                        f"""
                        Content:
                        {chunk['content']}
                        """
                    )

                context = "\n\n".join(context_parts)

                user_prompt = f"""
                        Documentation:

                        {context}

                        Question: 

                        {condensed_query}

                        Answer:
                        """

                answer = ollama_client.generate_response(
                    system_prompt=SYSTEM_PROMPT,
                    user_prompt=user_prompt,
                )
                for chunk in used_chunks:
                    sources.append({
                        "chunk_id": chunk["chunk_id"],
                        "document_id": chunk["document_id"],
                        "chunk_index": chunk["chunk_index"],
                        "document_title": chunk["document_title"],
                        "section_title": chunk["section_title"],
                        "similarity": chunk["similarity"],
                    })
                    chunk_ids.append(chunk["chunk_id"])

    # Save assistant response and its source IDs.
    conversation_service.add_message(
        db=db,
        conversation=conversation,
        role="assistant",
        content=answer,
        source_chunk_ids=chunk_ids,
    )
    return {
        "conversation_id": conversation_id,
        "query": query,
        "answer": answer,
        "sources": sources,
        "total_sources": len(sources),
    }
    