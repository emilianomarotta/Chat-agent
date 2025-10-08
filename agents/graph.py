import logging
from langgraph.graph import StateGraph, START, END
from core.config import settings
from constants.prompts import ASSISTANT_PROMPT
from agents.tools import TOOLS
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import MessagesState
from langgraph.graph import START, StateGraph
from langgraph.prebuilt import tools_condition, ToolNode
from langchain_core.messages import  SystemMessage


llm = ChatGoogleGenerativeAI(model=settings.gemini_model, temperature=0) 
llm_with_tools = llm.bind_tools(TOOLS)

sys_msg = SystemMessage(content=ASSISTANT_PROMPT)

def assistant(state: MessagesState):
    messages = state["messages"]
    if not messages or messages[0].__class__.__name__ != "SystemMessage":
        messages = [sys_msg] + messages
    response = llm_with_tools.invoke(messages)
    messages.append(response)
    return {"messages": messages}

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


builder = StateGraph(MessagesState)

builder.add_node("assistant", assistant)
builder.add_node("tools", ToolNode(TOOLS))

builder.add_edge(START, "assistant")
builder.add_conditional_edges(
    "assistant",
    tools_condition,
)
builder.add_edge("tools", "assistant")
graph = builder.compile()

graph


