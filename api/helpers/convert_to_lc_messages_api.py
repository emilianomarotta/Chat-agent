from api.models.message import MessageIn, ChatPayload
from typing import List
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage

def convert_to_lc_messages_api(messages: List[MessageIn]) -> List[BaseMessage]:
    """Converts FastAPI payload to LangChain BaseMessage objects."""
    lc_messages = []
    for msg in messages:
        if msg.role == "user":
            lc_messages.append(HumanMessage(content=msg.content))
        elif msg.role == "assistant":
            lc_messages.append(AIMessage(content=msg.content))
    return lc_messages