from sqlalchemy.orm import Session
from models.session import ChatSession
from models.message import ChatMessage
from schemas.session import ChatSessionResponse

# ===================== 会话 CURD =====================
"""创建新会话"""
def create_session(db: Session, user_id: int, title: str) -> ChatSessionResponse:
    new_session = ChatSession(user_id=user_id, title=title)
    db.add(new_session)
    db.commit()
    db.refresh(new_session)
    return ChatSessionResponse(
        id=new_session.id,
        title=new_session.title,
        created_at=new_session.created_at
    )

# 2. 获取当前用户所有会话（左侧列表）
def get_user_sessions(db: Session, user_id: int) -> list[ChatSessionResponse]:
    """获取用户的所有会话"""
    sessions = db.query(ChatSession).filter(ChatSession.user_id == user_id, ChatSession.is_deleted == 0).order_by(ChatSession.created_at.desc()).all()
    return [
        ChatSessionResponse(
            id=session.id,
            title=session.title,
            created_at=session.created_at
        ) for session in sessions
    ]

# 3. 校验会话是否存在（路由校验用）
def get_session_by_id(db: Session, session_id: int, user_id: int) -> ChatSession:
    return db.query(ChatSession).filter(ChatSession.id == session_id, ChatSession.user_id == user_id, ChatSession.is_deleted == 0).first()

# 4. 删除会话（软删除）
def delete_session_by_id(db: Session, user_id: int, session_id: int) -> None:
  session = get_session_by_id(db, session_id, user_id)
  if session:
        session.is_deleted = 1  # 标记为已删除
        db.query(ChatMessage).filter(ChatMessage.session_id == session_id).delete()  # 删除会话相关的消息记录（可选，根据业务需求决定是否删除历史消息）
        db.commit()
        return True
  return False


# 获取用户id
def get_user_id_by_session_id(db: Session, session_id: int) -> int:
    session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    if session:
        return session.user_id
    return None