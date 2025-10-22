from agents.graph import graph, langfuse_handler
import uuid
import logging

logger = logging.getLogger(__name__)

def run_graph_streamlit(messages, session_id=None):
    """
    Run the LangGraph graph with a list of messages and session_id, using thread_id for session management.
    If session_id is None, a new one is generated and returned.
    :param messages: List of messages in LangChain format.
    :param session_id: Unique identifier for the session (optional).
    :return: Dict with 'messages' and 'session_id'.
    """
    if not session_id:
        session_id = str(uuid.uuid4())
    state = {"messages": messages}
    logger.info(f"[run_graph_streamlit] session_id_before={session_id}")
    config = {"callbacks": [langfuse_handler], "configurable": {"thread_id": session_id}}
    result = graph.invoke(state, config)
    logger.info(f"graph state: {graph.get_state(config)}")
    logger.info(f"[run_graph_streamlit] session_id_after={session_id}")
    return {"messages": result["messages"], "session_id": session_id}