from agents.graph import graph

def run_graph_streamlit(messages):
    """
    Execute the LangGraph graph with a list of messages and return the final response.
    :param messages: Messages list in LangChain format.
    :return: List of messages with the graph response.
    """
    state = {"messages": messages}
    result = graph.invoke(state)
    return result["messages"]
