from langgraph.graph import StateGraph, START, END
from typing import TypedDict

class State(TypedDict):
    query: str
    intent: str  

def initial_node(state: State) -> State:
    return state

def contact_node(state: State) -> State:
    return state

def page_data_node(state: State) -> State:
    return state

def route_based_on_intent(state: State) -> str:
    return "contact"  

def build_graph() -> StateGraph:
    builder = StateGraph(State)

    builder.add_node("initial", initial_node)
    builder.add_node("contact", contact_node)
    builder.add_node("page_data", page_data_node)

    builder = build_graph()
    builder.add_edge(START, "initial")
    builder.add_conditional_edges("initial", route_based_on_intent, {"contact": "contact", "page_data": "page_data"})
    builder.add_edge("contact", END)
    builder.add_edge("page_data", END)

    graph = builder.compile()
    return graph


async def run_graph_for_query(query):
    graph = build_graph()