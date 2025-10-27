from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from agents.tools import TOOLS
from agents.models import llm
from agents.guardrails_utils.input_guardrail import input_guard
from agents.guardrails_utils.output_guardrail import output_guard
from helpers.prompt_loader import PromptLoader
from core.config import settings
import logging

logger = logging.getLogger(__name__)

llm_with_tools = llm.bind_tools(TOOLS)
MESSAGE_SUBSET = settings.llm_subset

def assistant(state):
    messages = state["messages"]
    llm_messages = [msg for msg in messages if not isinstance(msg, SystemMessage)][-MESSAGE_SUBSET:]
    conversation_summary = state.get("conversation_summary", None)
    base_prompt = PromptLoader.load_prompt(conversation_summary=conversation_summary)
    llm_messages = [SystemMessage(base_prompt)] + llm_messages
    response = llm_with_tools.invoke(llm_messages)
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
    """Decide whether to go to output_guard or summarization after input_guard."""
    return "output_guard" if state.get("input_guard_fixed") else "summarization"

def summarization_middleware(state):
    """Middleware to summarize conversation if it exceeds a certain length."""
    messages = state["messages"]
    max_length = settings.message_threshold
    conversation_summary = state.get("conversation_summary", None)

    non_system_messages = [msg for msg in messages if not isinstance(msg, SystemMessage)]
    logger.info(f"Current conversation length (excluding system messages): {len(non_system_messages)}")
    if len(non_system_messages) > max_length:
        logger.info("Conversation length exceeded the threshold. Summarizing...")
        summary_content = "\n".join([f"{type(msg).__name__}: {msg.content}" for msg in non_system_messages])

        summary_prompt = f"Summarize the following conversation briefly:\n\n{summary_content}\n\n"

        summary_response = llm.invoke([HumanMessage(content=summary_prompt)])

        conversation_summary = summary_response.content

    return {"messages": messages, "conversation_summary": conversation_summary}