from langchain_core.messages import SystemMessage
from constants.prompts import ASSISTANT_PROMPT
from agents.tools import TOOLS
from agents.models import llm

sys_msg = SystemMessage(content=ASSISTANT_PROMPT.render())

llm_with_tools = llm.bind_tools(TOOLS)

def assistant(state):
    messages = state["messages"]
    messages = [sys_msg] + messages
    response = llm_with_tools.invoke(messages)
    messages.append(response)
    return {"messages": messages}
