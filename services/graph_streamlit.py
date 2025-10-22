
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

    # Before state print (testing only)
    print("=" * 50)
    print(f"STATE BEFORE SUMMARIZATION FOR SESSION: [{session_id}]")
    print(f"{state}")
    print("=" * 50)

    result = graph.invoke(state, config=config)

    print("=" * 50)
    print(f"FINAL STATE AFTER GRAPH INVOCATION FOR SESSION: [{session_id}]")
    print(f"{result}")
    print("=" * 50)

    _session_states[session_id] = result
    return result["messages"]

def get_session_state(session_id):
    """Return the current state of a session."""
    return _session_states.get(session_id)
