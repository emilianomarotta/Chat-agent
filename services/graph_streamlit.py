
from agents.graph import graph, langfuse_handler

_session_states = {}

def run_graph_streamlit(messages, session_id):
    """
    Run the LangGraph  graph with a list of messages and session_id, maintaining state per session.
    :param messages: List of messages in LangChain format.
    :param session_id: Unique identifier for the session.
    :return: List of messages with the graph response.
    """
    state = _session_states.get(session_id, {"messages": []})
    state["messages"] = messages
    config = {"callbacks": [langfuse_handler]}
    result = graph.invoke(state, config=config)
    _session_states[session_id] = result
    return result["messages"]

def get_session_state(session_id):
    """Return the current state of a session."""
    return _session_states.get(session_id)
