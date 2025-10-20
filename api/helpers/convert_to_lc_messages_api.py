from api.models.message import MessageIn
from typing import List
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from api.models.message import MessageOut


def convert_to_lc_messages_api(messages: List[MessageIn]) -> List[BaseMessage]:
    """Converts FastAPI payload to LangChain BaseMessage objects."""
    lc_messages = []
    for msg in messages:
        if msg.role == "user":
            lc_messages.append(HumanMessage(content=msg.content))
        elif msg.role == "assistant":
            lc_messages.append(AIMessage(content=msg.content))
    return lc_messages


def convert_from_lc_messages_api(messages: List[BaseMessage]) -> List[MessageOut]:
    """Converts LangChain BaseMessage objects to API MessageOut objects with correct role."""
    def lc_message_to_role(m):
        if isinstance(m, HumanMessage):
            return "user"
        elif isinstance(m, AIMessage):
            return "assistant"
        elif isinstance(m, SystemMessage):
            return "system"
        return "unknown"
    return [MessageOut(role=lc_message_to_role(m), content=m.content) for m in messages]