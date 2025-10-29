from fastapi import APIRouter
from services.graph_service import run_graph 
from api.models.message import AudioInput, ChatPayload, ChatResponse, MessageIn
from api.helpers.convert_to_lc_messages_api import convert_to_lc_messages_api, convert_from_lc_messages_api
import logging
from fastapi import HTTPException
from services.audio_service import transcribe_audio

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/", response_model=ChatResponse)
async def chat_endpoint(payload: ChatPayload):
    try:
        business_id = payload.business_id
        logging.info(f"Received chat request for business_id: {business_id}")
        

        processed_messages = []
        transcribed_text = None
        for msg in payload.messages:
            if isinstance(msg.content, AudioInput):
                transcribed_text = await transcribe_audio(msg.content)
                processed_messages.append(MessageIn(role=msg.role, content=transcribed_text))
            else:
                processed_messages.append(msg)

        lc_messages = convert_to_lc_messages_api(processed_messages)
        
        result_state = run_graph(lc_messages, payload.session_id, business_id=business_id)
        messages_out = convert_from_lc_messages_api(result_state.get("messages", []))
        llm_response = messages_out[-1].content if messages_out else "[No response]"
        return ChatResponse(
            content=llm_response,
            tool=result_state.get("tool"),
            answer=result_state.get("answer"),
            messages=messages_out,
            state={
                "session_id": result_state.get("session_id"),
                "conversation_summary": result_state.get("conversation_summary")
            },
            transcribed_text=transcribed_text
        )
    except Exception as e:
        logging.error("Error processing chat request: %s", e)
        raise HTTPException(status_code=500, detail="Internal Server Error")
    