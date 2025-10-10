import streamlit as st
import requests
from core.config import settings
import time

API_URL = settings.api_url + "/chat/"

def stream_response(response):
    """Simulate streaming a response character by character."""
    for char in response:
        yield char
        time.sleep(0.005) 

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
                payload_messages = [
                    {"role": msg["role"], "content": msg["content"]} 
                    for msg in st.session_state.messages
                ]
                
                try:
                    response = requests.post(API_URL, json={"messages": payload_messages})
                    response.raise_for_status() 
                    
                    llm_response = response.json().get("content", "[Error en la respuesta de la API]")
                    
                except requests.exceptions.RequestException as e:
                    # ... Manejo de errores ...
                    llm_response = f"Error al conectar con la API: {e}."
                    st.error(llm_response)

            st.write_stream(stream_response(llm_response))
            st.session_state.messages.append({"role": "assistant", "content": llm_response})


if __name__ == "__main__":
    main()