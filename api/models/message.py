from pydantic import BaseModel
from typing import List

class MessageIn(BaseModel):
    role: str
    content: str

class ChatPayload(BaseModel):
    session_id: str
    messages: List[MessageIn]