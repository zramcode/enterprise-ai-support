from fastapi import APIRouter, Depends , HTTPException , status,  UploadFile, File
from app.schemas.conversation import ConversationResponse, ConversationCreate, ConversationDetailResponse, MessageResponse
from app.services import conversation_service
from sqlalchemy.orm import Session
from app.database.dependencies import get_db


router  = APIRouter()

@router.get("/", response_model = list[ConversationResponse])
def list_conversations(db : Session = Depends(get_db),):
    return conversation_service.list_conversations(db)