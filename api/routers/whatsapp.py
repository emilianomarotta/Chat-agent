from fastapi import APIRouter, Request, Query, HTTPException, status
from fastapi.responses import PlainTextResponse, JSONResponse
from api.models.whatsapp import (
    WhatsAppWebhook,
    WhatsAppMessageRequest,
    WhatsAppMessageResponse
)
from services.whatsapp_service import whatsapp_service
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/whatsapp", tags=["whatsapp"])


@router.get("/webhook", response_class=PlainTextResponse)
async def verify_webhook(
    mode: str = Query(None, alias="hub.mode"),
    token: str = Query(None, alias="hub.verify_token"),
    challenge: str = Query(None, alias="hub.challenge")
):
    """
    Webhook verification endpoint.
    WhatsApp will call this endpoint to verify the webhook.
    
    Expected query parameters:
    - hub.mode: should be "subscribe"
    - hub.verify_token: should match your WHATSAPP_VERIFY_TOKEN
    - hub.challenge: challenge string to return
    """
    logger.info(f"Webhook verification request: mode={mode}, token={'***' if token else None}")
    
    if not mode or not token:
        logger.warning("Missing mode or token in verification request")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing verification parameters"
        )
    
    challenge_response = whatsapp_service.verify_webhook(mode, token, challenge)
    
    if challenge_response:
        logger.info("Webhook verification successful")
        return challenge_response
    else:
        logger.error("Webhook verification failed")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Verification failed"
        )


@router.post("/webhook")
async def receive_message(request: Request):
    """
    Webhook endpoint to receive messages from WhatsApp.
    
    This endpoint receives notifications from WhatsApp Business API:
    - Incoming messages from users (text and audio)
    - Message status updates (sent, delivered, read)
    - Other events
    """
    try:
        body = await request.json()
        logger.info(f"Received webhook: {body}")
        
        webhook = WhatsAppWebhook(**body)
        
        result = await whatsapp_service.handle_webhook_message(body)
        
        if result.get("success"):
            return JSONResponse(
                status_code=status.HTTP_200_OK,
                content={"status": "ok", "result": result}
            )
        else:
            logger.error(f"Error processing webhook: {result.get('error')}")
            return JSONResponse(
                status_code=status.HTTP_200_OK,
                content={"status": "error", "message": result.get("error")}
            )
            
    except Exception as e:
        logger.error(f"Error in webhook endpoint: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"status": "error", "message": "Internal error"}
        )


@router.post("/send", response_model=WhatsAppMessageResponse)
async def send_message(message_request: WhatsAppMessageRequest):
    """
    Endpoint to send a message via WhatsApp.
    This can be used for manually sending messages or testing.
    
    Body:
    - to: Phone number (with country code, without +)
    - message: Text message to send
    - business_id: Optional business identifier
    """
    try:
        result = whatsapp_service.send_message(
            to=message_request.to,
            message=message_request.message
        )
        
        if result.get("success"):
            return WhatsAppMessageResponse(
                success=True,
                message_id=result.get("message_id")
            )
        else:
            return WhatsAppMessageResponse(
                success=False,
                error=result.get("error")
            )
            
    except Exception as e:
        logger.error(f"Error sending message: {str(e)}", exc_info=True)
        return WhatsAppMessageResponse(
            success=False,
            error=str(e)
        )


@router.get("/health")
async def health_check():
    """
    Health check endpoint for WhatsApp integration.
    """
    return {
        "status": "healthy",
        "service": "whatsapp",
        "configured": bool(whatsapp_service.api_url and whatsapp_service.access_token)
    }
