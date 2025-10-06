import time
import streamlit as st
import random

def query_llm(prompt):
    """Simulate calling an LLM API and returning a response."""

    time.sleep(2)  # Simulate network delay

    mock_responses = {
        "hello": "Hello! How can I help you today?",
        "help": "I'm here to assist you with any questions you may have about Sagitta.",
        "weather": "I don't have access to weather data yet, but that feature is coming soon!",
        "default": [
            "That's an interesting question. Let me help you with that.",
            "I understand what you're asking. Here's what I think...",
            "Thanks for your question. Based on that, I would say...",
            "Great question! Let me provide some insights on that.",
        ]
    }

    parsed_prompt = prompt.lower()
    for keyword, response in mock_responses.items():
        if keyword != "default" and keyword in parsed_prompt:
            return response
        
    return random.choice(mock_responses["default"])

def stream_response(response):
    """Simulate streaming a response character by character."""
    for char in response:
        yield char
        time.sleep(0.05)  # Simulate a small delay for streaming effect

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
            user_prompt = st.session_state.messages[-1]["content"]
            llm_response = query_llm(user_prompt)

            message_placeholder = st.empty()
            full_response = ""
            for response in stream_response(llm_response):
                full_response += response
                message_placeholder.markdown(full_response)
    st.session_state.messages.append({"role": "assistant", "content": full_response})