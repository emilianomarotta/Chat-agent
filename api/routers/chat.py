from fastapi import APIRouter
from services.graph_streamlit import run_graph_streamlit 
from api.models.message import ChatPayload
from api.helpers.convert_to_lc_messages_api import convert_to_lc_messages_api
import logging
from fastapi import HTTPException

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])

from services.graph_streamlit import run_graph_streamlit, get_session_state

@router.post("/")
async def chat_endpoint(payload: ChatPayload):
    try:
        logging.info("Received chat request with this message: %s", payload.messages)
        lc_messages = convert_to_lc_messages_api(payload.messages)
        result_messages = run_graph_streamlit(lc_messages, payload.session_id)
        llm_response = result_messages[-1].content if result_messages else "[No response]"
        logging.info("Sending chat response: %s", llm_response)
        return {"content": llm_response}
    except Exception as e:
        logging.error("Error processing chat request: %s", e)
        raise HTTPException(status_code=500, detail="Internal Server Error")
    