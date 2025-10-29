import streamlit as st
import requests
from core.config import settings
import time
import base64
from helpers.guardrail_config_loader import GuardrailConfig

business_id = st.text_input("Business ID", value="")

if business_id:
    guardrail_config = GuardrailConfig(business_id)
    company_name = guardrail_config.get_company_name()
else:
    company_name = "[Set Business ID]"

API_URL = settings.api_url + "/chat/"

def stream_response(response):
    """Simulate streaming a response character by character."""
    for char in response:
        yield char
        time.sleep(0.005) 

def main():

    st.set_page_config(page_title=f"Chat with {company_name}", layout="wide")
    st.header(f"Chat with {company_name}")

    if "messages" not in st.session_state.keys():
        st.session_state.messages = [{"role": "assistant", "content": f"Welcome! How can I assist you today?"}]

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    audio_input = st.audio_input("Record your message",label_visibility="collapsed", key="audio_input")

    if audio_input is not None:
        print("Audio input received")
        print(audio_input)
        audio_bytes = audio_input.read()
        audio_message = {
            "role": "user",
            "content": {"type": "audio", "base64": base64.b64encode(audio_bytes).decode("utf-8"), "mime_type": audio_input.type}
        }
        
        st.session_state.messages.append(audio_message)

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
                    payload = {
                        "business_id": business_id,
                        "session_id": st.session_state.get("session_id"),
                        "messages": payload_messages
                    }
                    response = requests.post(API_URL, json=payload)
                    response.raise_for_status()
                    data = response.json()

                    if data.get("transcribed_text"):
                        for msg in reversed(st.session_state.messages):
                            if isinstance(msg["content"], dict) and msg["content"].get("type") == "audio":
                                msg["content"] = data["transcribed_text"]
                                break

                    llm_response = data.get("content", "[Error in API response]")
                    
                    if "state" in data and "session_id" in data["state"]:
                        st.session_state.session_id = data["state"]["session_id"]
                except requests.exceptions.RequestException as e:
                    llm_response = f"Error connecting to API: {e}."
                    st.error(llm_response)

            st.write_stream(stream_response(llm_response))
            st.session_state.messages.append({"role": "assistant", "content": llm_response})


if __name__ == "__main__":
    main()