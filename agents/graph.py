
from typing import TypedDict
import litellm
import logging
from langgraph.graph import StateGraph, START, END
from core.config import settings
from constants.prompts import ASSISTANT_PROMPT
import json
from agents.tools import get_contact_info, rag_page_info

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MessagesState(TypedDict):
    messages: list
    tool_calls: list
    tool_result: str
    response: str


def get_tools_metadata():
    return [
        {
            "name": get_contact_info.__name__,
            "description": "Return contact information of the company (phone, email, address). Useful for any contact inquiries.",
            "parameters": {
                "type": "object",
                "properties": {},
            },
        },
        {
            "name": rag_page_info.__name__,
            "description": "Return hardcoded information about the company's AI services, regardless of input. Ignores any arguments.",
            "parameters": {
                "type": "object",
                "properties": {}
            },
        }
    ]

def get_tool_functions():
    return {
        "get_contact_info": get_contact_info,
        "rag_page_info": rag_page_info,
    }


async def assistant(state: MessagesState) -> MessagesState:
    messages = state.get("messages", [])
    logger.info(f"Assistant: Current messages: {messages}")
    system_prompt = {"role": "system", "content": ASSISTANT_PROMPT}
    if not messages or messages[0].get("role") != "system":
        messages = [system_prompt] + messages
    response = await litellm.acompletion(
        model="gemini/gemini-flash-lite-latest",
        messages=messages,
        api_key=settings.google_api_key,
        tools=get_tools_metadata(),
        tool_choice="auto",
    )
    msg = response.choices[0].message
    tool_calls = getattr(msg, "tool_calls", None)
    state["tool_calls"] = tool_calls or []
    if tool_calls:
        messages.append({"role": "assistant", "tool_calls": tool_calls})
        state["messages"] = messages
        state["response"] = ""
    else:
        content = msg.content
        state["response"] = content.strip() if content else ""
    return state


async def tools_node(state: MessagesState) -> MessagesState:
    tool_calls = state.get("tool_calls", [])
    messages = state.get("messages", [])
    if not tool_calls:
        return state
    tool_call = tool_calls[0]
    func_name = tool_call.function.name
    raw_args = tool_call.function.arguments
    if isinstance(raw_args, str):
        try:
            func_args = json.loads(raw_args)
        except json.JSONDecodeError:
            logger.error(f"Error decoding JSON arguments for tool: {raw_args}")
            func_args = {}
    else:
        func_args = raw_args if raw_args is not None else {}
    tool_functions = get_tool_functions()
    try:
        tool_result = tool_functions[func_name](**func_args)
    except Exception as e:
        tool_result = f"Error executing tool '{func_name}': {e}"
    messages.append({
        "role": "tool",
        "tool_call_id": tool_call.id,
        "content": tool_result,
        "name": func_name
    })
    state["messages"] = messages
    state["tool_result"] = tool_result

    response = await litellm.acompletion(
        model="gemini/gemini-flash-lite-latest",
        messages=messages,
        api_key=settings.google_api_key,
        tools=get_tools_metadata(),
        tool_choice="none", 
        max_tokens=256
    )
    msg = response.choices[0].message
    content = msg.content
    state["response"] = content.strip() if content else ""
    return state


def tools_condition(state: MessagesState):
    return "tools" if state.get("tool_calls") else END

def build_graph():
    builder = StateGraph(MessagesState)
    builder.add_node("assistant", assistant)
    builder.add_node("tools", tools_node)
    builder.add_edge(START, "assistant")
    builder.add_conditional_edges("assistant", tools_condition)
    builder.add_edge("tools", "assistant")
    compiled_graph = builder.compile()
   
    return compiled_graph

app = build_graph()


