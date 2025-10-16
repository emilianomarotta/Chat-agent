from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from agents.tools import TOOLS
from agents.models import llm
from agents.guardrails_utils.input_guardrail import input_guard
from agents.guardrails_utils.output_guardrail import output_guard
from helpers.prompt_loader import PromptLoader
import logging

logger = logging.getLogger(__name__)

sys_msg = SystemMessage(content=PromptLoader.load_prompt())

llm_with_tools = llm.bind_tools(TOOLS)

def assistant(state):
    messages = state["messages"]
    messages = [sys_msg] + messages
    response = llm_with_tools.invoke(messages)
    messages.append(response)
    return {"messages": messages}


def input_guard_node(state):
    messages = list(state["messages"])
    if not messages:
        return {"messages": messages}
    
    input_guard_fixed = False
    try:
        original_content = messages[-1].content
        result = input_guard.validate(original_content)
        validated_output = getattr(result, "validated_output", None)
        
        if validated_output and validated_output != original_content:
            logger.info(f"Input guard modified the message: '{original_content}' -> '{validated_output}'")
            last_message = messages[-1]
            if isinstance(last_message, HumanMessage):
                messages[-1] = HumanMessage(content=validated_output)
            else:
                messages[-1] = type(last_message)(content=validated_output)
            input_guard_fixed = True
    except AttributeError as e:
        logger.error(f"Error accessing message content in input guard: {e}")
    
    return {"messages": messages, "input_guard_fixed": input_guard_fixed}


def output_guard_node(state):
    messages = list(state["messages"])
    if not messages:
        return {"messages": messages}
    
    try:
        original_content = messages[-1].content
        result = output_guard.validate(original_content)
        validated_output = getattr(result, "validated_output", None)
        
        if validated_output and validated_output != original_content:
            logger.info(f"Output guard modified the message: '{original_content}' -> '{validated_output}'")
            last_message = messages[-1]
            if isinstance(last_message, AIMessage):
                messages[-1] = AIMessage(content=validated_output)
            else:
                messages[-1] = type(last_message)(content=validated_output)
    except AttributeError as e:
        logger.error(f"Error accessing message content in output guard: {e}")
    
    return {"messages": messages}


def input_guard_condition(state):
    """Decide whether to go to output_guard or assistant after input_guard."""
    return "output_guard" if state.get("input_guard_fixed") else "assistant"