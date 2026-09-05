from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.middleware.auth import get_current_user
from app.schemas.chatbot_schema import ChatRequest, ChatResponse
from app.services.chatbot_service import answer_question

router = APIRouter(prefix="/chatbot", tags=["chatbot"])


@router.post("/ask", response_model=ChatResponse)
def ask(payload: ChatRequest, db: Session = Depends(get_db), user=Depends(get_current_user)):
    return answer_question(db, user, payload.message)
