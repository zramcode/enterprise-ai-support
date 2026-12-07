from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.schemas.search import SearchRequest, SearchResponse
from app.ai.retrieval.retrieval import retrieve_relevant_chunks


router = APIRouter()


@router.post(
    "/",
    response_model=SearchResponse,
)
def search_documents(
    search_data: SearchRequest,
    db: Session = Depends(get_db),
):
    try:
        results = retrieve_relevant_chunks(
            db=db,
            query=search_data.query,
            top_k=search_data.top_k,
        )

        return SearchResponse(
            query=search_data.query,
            results=results,
            total_results=len(results),
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc