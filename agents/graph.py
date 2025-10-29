from langgraph.graph import StateGraph, START, END
from agents.state import CustomState
from langgraph.prebuilt import tools_condition
from agents.nodes import assistant, input_guard_node, output_guard_node, input_guard_condition, summarization_middleware, tool_node
from helpers.langfuse_handler import langfuse_handler
from langgraph.checkpoint.postgres import PostgresSaver
from core.config import settings

POSTGRES_URL = settings.postgres_url

_db_saver_cm = PostgresSaver.from_conn_string(POSTGRES_URL)
db_saver = _db_saver_cm.__enter__()

db_saver.setup()

builder = StateGraph(CustomState)

builder.add_node("input_guard", input_guard_node)
builder.add_node("summarization", summarization_middleware)
builder.add_node("assistant", assistant)
builder.add_node("output_guard", output_guard_node)
builder.add_node("tools", tool_node)

builder.add_edge(START, "input_guard")

builder.add_conditional_edges(
    "input_guard",
    input_guard_condition,
    {
        "summarization": "summarization",
        "output_guard": "output_guard"
    }
)
builder.add_edge("summarization", "assistant")
builder.add_conditional_edges(
    "assistant",
    tools_condition,
    {
        "tools": "tools",
        END: "output_guard"
    }
)
builder.add_edge("tools", "assistant")
builder.add_edge("output_guard", END)

graph = builder.compile(checkpointer=db_saver)
