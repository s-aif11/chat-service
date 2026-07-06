from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from schemas.chat_schema import ChatRequest, ChatResponse
from services.rag_service import RagService

router = APIRouter(prefix="/chat", tags=["Chat"])
rag_service = RagService()


@router.post("/", response_model=ChatResponse)
def handle_chat_interaction(payload: ChatRequest, db: Session = Depends(get_db)):
    bot_reply, found_in_store = rag_service.process_rag_query(payload.message, db)
    return ChatResponse(session_id=payload.session_id, response=bot_reply, found_in_store=found_in_store)
