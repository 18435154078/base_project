from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional
from fastapi import HTTPException
from sqlalchemy.orm import Session
from database import get_db

from rag.knowledge_base_service import knowledge_base_service
from agent.agent_chain import agent_chain
from pydantic import Field, field_validator
from schemas.response import ApiResponse

router = APIRouter(prefix="/api/chat", tags=["对话接口"])

class ChatRequest(BaseModel):
    message: str = Field(..., description="用户输入的消息")
    session_id: Optional[str] = Field(None, description="会话ID，用于区分不同用户的对话历史")
    @field_validator("message")
    def check_message_not_empty(cls, v):
        if not v or not v.strip():
            raise HTTPException(status_code=400, detail="message不能为空")
        return v.strip()

    @field_validator("session_id")
    def check_session_id_not_empty(cls, v):
        if not v or not v.strip():
            raise HTTPException(status_code=400, detail="session_id不能为空")
        return v.strip()

@router.post("/")
async def chat(req: ChatRequest):
    message = req.message
    session_id = req.session_id
    response = knowledge_base_service.chat(message, session_id)
    return ApiResponse(data=response)


@router.post("/stream")
async def chat_stream(db: Session = Depends(get_db), req: ChatRequest = {"message": None, "session_id": None}):
    message = req.message
    session_id = req.session_id
    return agent_chain.chat(db,message, session_id)
    


@router.post("/agent_chat")
async def get_knowledge_info(req: ChatRequest):
    message = req.message
    session_id = req.session_id
    return agent_chain.chat(message, session_id)
    