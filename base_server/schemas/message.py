from pydantic import BaseModel

class ChatMessageResponse(BaseModel):
  role: str
  content: str
  thinking: str | None
  id: int
  user_id: int
  session_id: int
  class Config:
    orm_mode = True