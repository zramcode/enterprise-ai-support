from fastapi import APIRouter
from app.api.v1.endpoints import documents, search , answer

api_router = APIRouter()

api_router.include_router(documents.router,
                        prefix="/documents",
                        tags=["Documents"],)
api_router.include_router(search.router,
                   prefix = "/search",
                   tags=["Search"])
api_router.include_router(
    answer.router,
    prefix="/answers",
    tags=["Answers"],
)