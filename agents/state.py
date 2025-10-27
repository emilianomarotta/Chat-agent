from typing import Optional
from langgraph.graph import MessagesState

class CustomState(MessagesState):
    """
    Custom state that adds fixed attributes 'tool', 'answer', 'conversation_summary', and 'business_id'.
    """
    tool: Optional[str] = None
    answer: Optional[str] = None
    conversation_summary: Optional[str] = None
    business_id: str
    
    def as_dict(self):
        return {"tool": self.tool, "answer": self.answer, "conversation_summary": self.conversation_summary, "business_id": self.business_id}

    def __repr__(self):
        return f"CustomState(tool={self.tool!r}, answer={self.answer!r}, conversation_summary={self.conversation_summary!r}, business_id={self.business_id!r})"
