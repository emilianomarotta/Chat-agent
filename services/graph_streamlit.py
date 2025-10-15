from agents.graph import graph, langfuse_handler

def run_graph_streamlit(messages):
    """
    Execute the LangGraph graph with a list of messages and return the final response.
    :param messages: Messages list in LangChain format.
    :return: List of messages with the graph response.
    """
    state = {"messages": messages}
    
    config = {"callbacks": [langfuse_handler]}
    result = graph.invoke(state, config=config)
    
    return result["messages"]
