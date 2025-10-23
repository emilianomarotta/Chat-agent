from typing import Optional
from langgraph.graph import MessagesState


class CustomState(MessagesState):
    """
    Custom state that adds fixed attributes 'tool', 'answer', and 'conversation_summary'.
    """
    tool: Optional[str] = None
    answer: Optional[str] = None
    conversation_summary: Optional[str] = None

    def as_dict(self):
        return {"tool": self.tool, "answer": self.answer, "conversation_summary": self.conversation_summary}

    def __repr__(self):
        return f"CustomState(tool={self.tool!r}, answer={self.answer!r}, conversation_summary={self.conversation_summary!r})"
