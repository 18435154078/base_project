from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from schemas.message import ChatMessageResponse
from schemas.response import ApiResponse
from typing import List
from crud.message import get_messages
from core.security import get_current_user


router = APIRouter(
  prefix="/api/message",
  tags=["消息管理"],
  dependencies=[Depends(get_current_user)]
)

@router.get("/history/{session_id}", response_model=ApiResponse[List[ChatMessageResponse]])
async def get_history(db: Session = Depends(get_db), session_id: int = None):
  response = get_messages(db, session_id)
  return ApiResponse(data=response)