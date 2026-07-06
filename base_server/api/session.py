from fastapi import APIRouter, Depends
from schemas.session import ChatSessionResponse
from typing import List, Dict
from sqlalchemy.orm import Session
from schemas.response import ApiResponse
from database import get_db
from crud.session import create_session, get_user_sessions, get_session_by_id, delete_session_by_id
from core.security import get_current_user


router = APIRouter(
  prefix="/api/session",
  tags=["会话管理"],
  dependencies=[Depends(get_current_user)]
)

# 会话列表
@router.get('/list', response_model=ApiResponse[List[ChatSessionResponse]])
def get_sessions(db:Session = Depends(get_db), user_id:int = None) -> ApiResponse[List[ChatSessionResponse]]:
  response = get_user_sessions(db, user_id)
  return ApiResponse(data=response)


# 创建会话
@router.post('/add', response_model=ApiResponse[ChatSessionResponse])
def add_session(db:Session = Depends(get_db), request: Dict = {"user_id": None, "title": None}):
  response = create_session(db, request.get("user_id"), request.get("title"))
  return ApiResponse(data=response)


# 删除会话
@router.delete('/delete/{session_id}', response_model=ApiResponse[str])
def delete_session(db:Session = Depends(get_db), user_id:int = None, session_id:int = None):
  success = delete_session_by_id(db, user_id, session_id)
  if success:
      return ApiResponse(data="会话删除成功")
  else:
      return ApiResponse(code=500, msg="会话删除失败")

# 你聊天接口里判断 session_id 是否有效
@router.get('/check/{session_id}')
def is_session_exists(db: Session = Depends(get_db), user_id: int = None, session_id: int = None):
    return get_session_by_id(db, session_id, user_id) is not None


