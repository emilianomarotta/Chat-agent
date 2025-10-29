
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class AudioInput(BaseModel):
    type: str
    base64: str
    mime_type: str

class MessageIn(BaseModel):
    role: str
    content: str | AudioInput

class MessageOut(BaseModel):
    role: str
    content: str

class ChatPayload(BaseModel):
    business_id: str
    session_id: Optional[str] = None
    messages: List[MessageIn]

class ChatResponse(BaseModel):
    content: str
    tool: Optional[str] = None
    answer: Optional[str] = None
    messages: List[MessageOut]
    state: Optional[Dict[str, Any]] = None
    transcribed_text: Optional[str] = None
