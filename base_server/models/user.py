# 数据库模型
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from database import Base
from sqlalchemy.orm import relationship

class User(Base):
    __tablename__ = "users"  # 表名

    id = Column(Integer, primary_key=True, index=True)  # 主键
    username = Column(String(50), unique=True, index=True, nullable=False, comment="用户名")  # 用户名
    hashed_password = Column(String(255), nullable=False, comment="哈希密码")  # 哈希密码
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")  # 创建时间

    
    sessions = relationship("ChatSession", back_populates="user", cascade="all, delete-orphan")  # 与ChatSession的关系，级联删除用户时删除会话