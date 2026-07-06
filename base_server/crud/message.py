from sqlalchemy.orm import Session
from models.message import ChatMessage
from schemas.message import ChatMessageResponse
from crud.session import get_user_id_by_session_id

# ===================== 消息 CURD =====================
"""创建新消息"""
def add_message(db: Session, session_id: int, content: str, role: str, thinking: str = "") -> ChatMessageResponse:
  user_id = get_user_id_by_session_id(db, session_id)
  if user_id is None:
    return None  # 会话不存在
  new_message = ChatMessage(session_id=session_id, content=content, thinking=thinking, role=role, user_id=user_id)
  db.add(new_message)
  db.commit()
  db.refresh(new_message)
  return ChatMessageResponse(
      id=new_message.id,
      role=new_message.role,
      content=new_message.content,
      thinking=new_message.thinking,
      user_id=new_message.user_id,
      session_id=new_message.session_id
  )

"""获取历史消息"""
def get_messages(db: Session, session_id: int) -> list[ChatMessageResponse]:
  return db.query(ChatMessage).filter(ChatMessage.session_id == session_id).all()