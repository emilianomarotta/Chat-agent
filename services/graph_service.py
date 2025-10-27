from agents.graph import graph, langfuse_handler
import uuid
import logging
from helpers.contact_config_loader import ContactConfigLoader
from helpers.prompt_loader import PromptLoader
from helpers.guardrail_config_loader import GuardrailConfig

logger = logging.getLogger(__name__)

def run_graph(messages, session_id=None, business_id=None):
    """
    Run the LangGraph graph with a list of messages and session_id, using thread_id for session management.
    If session_id is None, a new one is generated and returned.
    :param messages: List of messages in LangChain format.
    :param session_id: Unique identifier for the session (optional).
    :param business_id: Business identifier for multi-tenant logic (optional).
    :return: Dict with 'messages' and 'session_id'.
    """
    if not session_id:
        contact_info = ContactConfigLoader.get_contact_info(business_id)
        prompt = PromptLoader.load_prompt(business_id)
        guardrail = GuardrailConfig(business_id)
        session_id = str(uuid.uuid4())
    state = {"messages": messages}

    if business_id:
        state["business_id"] = business_id
    logger.info(f"[graph_execution] session_id_before={session_id}, business_id={state.get('business_id')}")
    config = {"callbacks": [langfuse_handler], "configurable": {"thread_id": session_id}}
    result = graph.invoke(state, config)
    
    full_state = graph.get_state(config)
    logger.info(f"conversation summary: {full_state.values.get('conversation_summary', 'NOT GENERATED')}\n")
    logger.info(f"[graph_execution] session_id_after={session_id}")

    return {"messages": result["messages"], 
            "session_id": session_id, 
            "conversation_summary": result.get("conversation_summary", None)}