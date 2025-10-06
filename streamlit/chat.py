import time
import streamlit as st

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
            # Simulate a streaming response
            message_placeholder = st.empty()
            full_response = ""
            for response in ["This", " is", " a", " placeholder", " response"]:
                full_response += response
                message_placeholder.markdown(full_response + " ")
                time.sleep(0.5)  # Simulate a delay for streaming effect
            message_placeholder.markdown(full_response)
    st.session_state.messages.append({"role": "assistant", "content": full_response})