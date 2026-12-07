from app.services import rag_service
from app.schemas.answer import  AnswerSource, AnswerResponse, AnswerRequest
from fastapi import APIRouter, Depends , HTTPException , status,  UploadFile, File
from sqlalchemy.orm import Session
from app.database.dependencies import get_db

router  = APIRouter()

@router.post("/", response_model=AnswerResponse)
def answer_question(
    request: AnswerRequest,
    db: Session = Depends(get_db),
):
    try:
        result = rag_service.generate_answer(
            db=db,
            query=request.query,
            top_k=request.top_k,
            conversation_id=request.conversation_id,
        )
        return AnswerResponse(**result)
    
    except LookupError as exc:
       raise HTTPException(
        status_code=404,
        detail=str(exc),
    ) from exc



    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except RuntimeError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc),
        ) from exc