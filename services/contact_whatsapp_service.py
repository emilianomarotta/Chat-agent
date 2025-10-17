import os
import requests
from typing import Dict, Any
from core.config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

WHATSAPP_API_URL = settings.whatsapp_api_url
WHATSAPP_TOKEN = settings.whatsapp_token
WHATSAPP_TO = settings.whatsapp_to

def send_whatsapp_message(user_data: Dict[str, Any]) -> dict:
    """
    Send a WhatsApp message to the company with the user's data.
    user_data: Dictionary with the user's data to send.
    """
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    message_body = f"New user contact requested:\n" + "\n".join(f"{k}: {v}" for k, v in user_data.items())
    payload = {
        "messaging_product": "whatsapp",
        "to": WHATSAPP_TO,
        "type": "text",
        "text": {"body": message_body}
    }
    response = requests.post(WHATSAPP_API_URL, headers=headers, json=payload)
    # Log detallado para depuración
    logger.info("WhatsApp API status: %s", response.status_code)
    logger.info("WhatsApp API response: %s", response.text)
    try:
        return response.json()
    except Exception:
        logger.error("Error decoding WhatsApp API response: %s", response.text)
        return {"error": "Could not decode the response", "status_code": response.status_code, "raw_response": response.text}
