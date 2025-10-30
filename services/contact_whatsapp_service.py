import os
import requests
from typing import Dict, Any
from core.config import settings
from helpers.whatsapp_config_loader import WhatsAppConfigLoader
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

WHATSAPP_TO = settings.whatsapp_to
WHATSAPP_API_BASE_URL = settings.whatsapp_api_url

def send_whatsapp_message(user_data: Dict[str, Any], business_id: str = None) -> dict:
    """
    Send a WhatsApp message to the company with the user's data.
    
    :param user_data: Dictionary with the user's data to send.
    :param business_id: Business identifier to get WhatsApp credentials from MongoDB
    :return: API response
    """
    config = WhatsAppConfigLoader.get_whatsapp_config(business_id)
    if not config:
        logger.error(f"No WhatsApp configuration found for business_id: {business_id}")
        return {
            "error": f"No WhatsApp configuration found for business: {business_id}",
            "status_code": 500
        }
    
    phone_number_id = config.get('phone_number_id')
    api_url = f"{WHATSAPP_API_BASE_URL}/{phone_number_id}/messages"
    token = config.get('token')
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    message_body = f"New user contact requested:\n" + "\n".join(f"{k}: {v}" for k, v in user_data.items())
    payload = {
        "messaging_product": "whatsapp",
        "to": WHATSAPP_TO,
        "type": "text",
        "text": {"body": message_body}
    }
    response = requests.post(api_url, headers=headers, json=payload)
    logger.info("WhatsApp API status: %s", response.status_code)
    logger.info("WhatsApp API response: %s", response.text)
    try:
        return response.json()
    except Exception:
        logger.error("Error decoding WhatsApp API response: %s", response.text)
        return {"error": "Could not decode the response", "status_code": response.status_code, "raw_response": response.text}
