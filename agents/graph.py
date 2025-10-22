from langgraph.graph import StateGraph, START, END, MessagesState
from langgraph.prebuilt import tools_condition, ToolNode
from agents.tools import TOOLS
from agents.nodes import assistant, input_guard_node, output_guard_node, input_guard_condition, summarization_middleware
from helpers.langfuse_handler import langfuse_handler

builder = StateGraph(MessagesState)

builder.add_node("input_guard", input_guard_node)
builder.add_node("summarization", summarization_middleware)
builder.add_node("assistant", assistant)
builder.add_node("output_guard", output_guard_node)
builder.add_node("tools", ToolNode(TOOLS))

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
graph = builder.compile()
