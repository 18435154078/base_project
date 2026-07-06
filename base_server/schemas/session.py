from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

# 会话响应模型
class ChatSessionResponse(BaseModel):
    id: int
    title: str
    created_at: datetime

    class Config:
        orm_mode = True