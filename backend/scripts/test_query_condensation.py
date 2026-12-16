
from app.database.session import SessionLocal
from app.services.query_condensation import condense_question_with_llm


db = SessionLocal()

try:
    conversation_id = 1

    current_question = ""

    result = condense_question_with_llm(
        db=db,
        conversation_id=conversation_id,
        current_question=current_question,
    )

    print("Original question:")
    print(current_question)

    print("\nCondensed question:")
    print(result)

finally:
    db.close()
