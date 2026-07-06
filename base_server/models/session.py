
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from database import Base

class ChatSession(Base):
  __tablename__ = 'chat_sessions'

  id = Column(Integer, primary_key=True, index=True)
  user_id = Column(Integer, ForeignKey('users.id'), nullable=False, comment="用户ID")
  title = Column(String(255), nullable=False, comment="会话标题")
  created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
  updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), comment="更新时间")
  is_deleted = Column(Integer, default=0, comment="是否删除（0-未删除，1-已删除）")

  # 关联用户对象（可选，方便查询会话时获取用户信息）
  user = relationship("User", back_populates="sessions")

  messages = relationship("ChatMessage", back_populates="sessions", cascade="all, delete-orphan")