from typing import TypedDict
import litellm
import logging
from langgraph.graph import StateGraph, START, END
from constants.prompts import CLASSIFIER_PROMPT
from core.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class State(TypedDict):
    query: str
    intent: str  

async def initial_node(state: State) -> State:
    query = state["query"]
    prompt = CLASSIFIER_PROMPT.format(query=query)
    
    response = await litellm.acompletion(
        model="gemini/gemini-flash-lite-latest",
        messages=[{"role": "user", "content": prompt}],
        api_key=settings.google_api_key,
        max_tokens=10
    )
    
    intent = response.choices[0].message.content.strip().lower()
    if intent not in ["contact", "pageinfo"]:
        logging.warning(f"Unexpected intent '{intent}', defaulting to 'pageinfo'")
        intent = "pageinfo"
    
    state["intent"] = intent
    return state

def contact_node(state: State) -> State:
    return state

def page_data_node(state: State) -> State:
    return state

def route_based_on_intent(state: State) -> str:
    return state["intent"]

def build_graph():
    graph = StateGraph(State)

    graph.add_node("initial", initial_node)
    graph.add_node("contact", contact_node)
    graph.add_node("page_data", page_data_node)

    graph.add_edge(START, "initial")
    graph.add_conditional_edges("initial", route_based_on_intent, {"contact": "contact", "pageinfo": "page_data"})
    graph.add_edge("contact", END)
    graph.add_edge("page_data", END)

    return graph.compile()

app = build_graph()

