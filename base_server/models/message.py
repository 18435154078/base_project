from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime
from sqlalchemy.sql import func

class ChatMessage(Base):
  __tablename__ = 'messages'
  id = Column(Integer, primary_key=True, index=True)
  session_id = Column(Integer, ForeignKey('chat_sessions.id'), nullable=False, comment="会话ID")
  user_id = Column(Integer, ForeignKey('users.id'), nullable=False, comment="用户ID")
  role = Column(String(255), nullable=False, comment="角色")
  content = Column(String(255), nullable=False, comment="消息内容")
  thinking = Column(String(255), nullable=True, comment="AI思考内容", default="")
  created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")

  sessions = relationship("ChatSession", back_populates="messages")