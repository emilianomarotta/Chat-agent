import time
import streamlit as st
import sys
import os
from services.graph_streamlit import run_graph_streamlit
from langchain_core.messages import HumanMessage, AIMessage

def stream_response(response):
    """Simulate streaming a response character by character."""
    for char in response:
        yield char
        time.sleep(0.002)

def convert_to_lc_messages(messages):
    """
    Convert the Streamlit message history to LangChain Message objects.
    """
    lc_messages = []
    for msg in messages:
        if msg["role"] == "user":
            lc_messages.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "assistant":
            lc_messages.append(AIMessage(content=msg["content"]))
    return lc_messages

def main():
    st.set_page_config(page_title="Chat with Sagitta", layout="wide")
    st.header("Chat with Sagitta")

    if "messages" not in st.session_state.keys():
        st.session_state.messages = [{"role": "assistant", "content": "Welcome to Sagitta! How can I assist you today?"}]

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    if prompt := st.chat_input():
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)

    if st.session_state.messages[-1]["role"] != "assistant":
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                lc_messages = convert_to_lc_messages(st.session_state.messages)
                result_messages = run_graph_streamlit(lc_messages)
                llm_response = result_messages[-1].content if result_messages else "[No response]"

                message_placeholder = st.empty()
                full_response = ""
                for response in stream_response(llm_response):
                    full_response += response
                    message_placeholder.markdown(full_response)

                st.session_state.messages.append({"role": "assistant", "content": llm_response})

if __name__ == "__main__":
    main()