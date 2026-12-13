from sqlalchemy.orm import Session
from app.config import settings
from app.ai.retrieval.retrieval import retrieve_relevant_chunks
from app.ai.llm.ollama_client import ollama_client
from app.services import conversation_service, query_condensation
from app.services.context_builder import build_context

SYSTEM_PROMPT = """
You are an IT support assistant.
Copy the relevant instructions from the documentation. Do not add anything that is not written in it.
Keep the answer to 1-3 short sentences.
Reply in the same language as the question."""

def generate_answer(
    db: Session,
    query: str,
    top_k: int = settings.RETRIEVAL_TOP_K,
    conversation_id: int | None = None,
) -> dict:
    sources = []
    chunk_ids = []
    if not query.strip():
        raise ValueError("Question cannot be empty.")

# 1. Create a new conversation or validate existing one.
    if conversation_id is None:
        conversation = conversation_service.create_conversation(
            db=db,
        )
        conversation_id = conversation.id
        condensed_query = query
    else:
        conversation = conversation_service.get_conversation(
            db=db,
            conversation_id=conversation_id,
        )
        condensed_query = query_condensation.condense_question(
                db=db,
                conversation_id=conversation.id,
                current_question=query,
            )
  
 # 3. Save the original user question.
    conversation_service.add_message(
        db=db,
        conversation=conversation,
        role="user",
        content=query,
    )
    
    # Step 1: Retrieve relevant chunks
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
            #[Source {index}]
            #Document: {chunk['document_title']}
            #Section: {chunk['section_title'] or 'N/A'}
            context_parts = []
            for index, chunk in enumerate(used_chunks, start=1):
                context_parts.append(
                    f"""
                        Content:
                        {chunk['content']}
                        """
                )

            context = "\n\n".join(context_parts)
            
            # Step 4: Build user prompt
            user_prompt = f"""
                        Documentation:
                    
                        {context}
                    
                        Question: 
                    
                        {condensed_query}
                    
                        Answer:
                        """
        
            # Step 5: Generate answer
            answer = ollama_client.generate_response(
                system_prompt=SYSTEM_PROMPT,
                user_prompt=user_prompt,
            )
            # Step 6: Prepare source information
            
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

      # 7. Save assistant response and its source IDs.
    conversation_service.add_message(
        db=db,
        conversation=conversation,
        role="assistant",
        content=answer,
        source_chunk_ids=chunk_ids,
    )
    return {
        "conversation_id" : conversation_id,
        "query": query,
        "answer": answer,
        "sources": sources,
        "total_sources": len(sources),
    }
    