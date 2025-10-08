from langchain_core.messages import SystemMessage
from constants.prompts import ASSISTANT_PROMPT
from agents.models import llm_with_tools

sys_msg = SystemMessage(content=ASSISTANT_PROMPT)

def assistant(state):
    messages = state["messages"]
    if not messages or messages[0].__class__.__name__ != "SystemMessage":
        messages = [sys_msg] + messages
    response = llm_with_tools.invoke(messages)
    messages.append(response)
    return {"messages": messages}
