import requests
import logging
import os
import tempfile
from typing import Dict, Any, Optional
from core.config import settings
from services.graph_service import run_graph
from langchain_core.messages import HumanMessage, AIMessage
from helpers.whatsapp_config_loader import WhatsAppConfigLoader
from services.business_information_service import get_business_by_phone_number_id
from services.audio_service import transcribe_audio_file


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WhatsAppService:
    """Service to handle WhatsApp Business API interactions"""
    
    def __init__(self):
        self.verify_token = settings.whatsapp_verify_token
        self.whatsapp_api_base_url = settings.whatsapp_api_url
        
        self.user_sessions: Dict[str, str] = {}
    
    def get_whatsapp_credentials(self, business_id: str) -> Optional[Dict[str, str]]:
        """
        Get WhatsApp credentials from MongoDB for a specific business.
        
        :param business_id: Business identifier
        :return: Dict with 'token', 'phone_number_id', and 'api_url', or None if not found
        """
        config = WhatsAppConfigLoader.get_whatsapp_config(business_id)
        if config:
            phone_number_id = config.get('phone_number_id')
            return {
                'token': config.get('token'),
                'phone_number_id': phone_number_id,
                'api_url': f"{self.whatsapp_api_base_url}/{phone_number_id}/messages"
            }
        return None
    
    def verify_webhook(self, mode: str, token: str, challenge: str) -> Optional[str]:
        """
        Verify the webhook subscription.
        WhatsApp will send a GET request to verify the webhook.
        
        :param mode: Should be 'subscribe'
        :param token: Should match WHATSAPP_VERIFY_TOKEN
        :param challenge: Challenge string to return
        :return: Challenge string if valid, None otherwise
        """
        if mode == "subscribe" and token == self.verify_token:
            logger.info("Webhook verified successfully")
            return challenge
        else:
            logger.warning(f"Webhook verification failed. Mode: {mode}, Token valid: {token == self.verify_token}")
            return None
    
    def send_message(self, to: str, message: str, business_id: str = None) -> Dict[str, Any]:
        """
        Send a text message via WhatsApp Business API.
        
        :param to: Phone number to send to (with country code, without +)
        :param message: Text message to send
        :param business_id: Business identifier to get WhatsApp credentials
        :return: API response
        """
        credentials = self.get_whatsapp_credentials(business_id)
        if not credentials:
            logger.error(f"No WhatsApp credentials found for business_id: {business_id}")
            return {
                "success": False,
                "error": f"No WhatsApp configuration found for business: {business_id}"
            }
        
        url = credentials['api_url']
        access_token = credentials['token']
        
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": to,
            "type": "text",
            "text": {
                "preview_url": False,
                "body": message
            }
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload)
            response.raise_for_status()
            
            result = response.json()
            logger.info(f"Message sent successfully to {to}. Message ID: {result.get('messages', [{}])[0].get('id')}")
            return {
                "success": True,
                "message_id": result.get("messages", [{}])[0].get("id"),
                "response": result
            }
        except requests.exceptions.RequestException as e:
            logger.error(f"Error sending WhatsApp message: {str(e)}")
            logger.error(f"Response: {e.response.text if hasattr(e, 'response') else 'No response'}")
            return {
                "success": False,
                "error": str(e),
                "response": e.response.text if hasattr(e, 'response') else None
            }
    
    def mark_as_read(self, message_id: str, business_id: str = None) -> bool:
        """
        Mark a message as read.
        
        :param message_id: ID of the message to mark as read
        :param business_id: Business identifier to get WhatsApp credentials
        :return: True if successful
        """
        credentials = self.get_whatsapp_credentials(business_id)
        if not credentials:
            logger.error(f"No WhatsApp credentials found for business_id: {business_id}")
            return False
        
        url = credentials['api_url']
        access_token = credentials['token']
        
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "messaging_product": "whatsapp",
            "status": "read",
            "message_id": message_id
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload)
            response.raise_for_status()
            logger.info(f"Message {message_id} marked as read")
            return True
        except Exception as e:
            logger.error(f"Error marking message as read: {str(e)}")
            return False
    
    def get_or_create_session(self, phone_number: str) -> str:
        """
        Get existing session or create a new one for a phone number.
        
        :param phone_number: User's phone number
        :return: Session ID
        """
        if phone_number not in self.user_sessions:
            session_id = f"whatsapp_{phone_number}"
            self.user_sessions[phone_number] = session_id
            logger.info(f"Created new session for {phone_number}: {session_id}")
        else:
            session_id = self.user_sessions[phone_number]
            logger.info(f"Using existing session for {phone_number}: {session_id}")
        
        return session_id
    
    def download_whatsapp_media(self, media_id: str, business_id: str) -> Optional[str]:
        """
        Download media file from WhatsApp.
        
        :param media_id: WhatsApp media ID
        :param business_id: Business identifier to get WhatsApp credentials
        :return: Path to downloaded file, or None if failed
        """
        try:
            credentials = self.get_whatsapp_credentials(business_id)
            if not credentials:
                logger.error(f"No WhatsApp credentials found for business_id: {business_id}")
                return None
            
            access_token = credentials['token']
            
            media_url = f"{self.whatsapp_api_base_url}/{media_id}"
            headers = {"Authorization": f"Bearer {access_token}"}
            
            response = requests.get(media_url, headers=headers)
            response.raise_for_status()
            
            media_data = response.json()
            download_url = media_data.get("url")
            mime_type = media_data.get("mime_type", "audio/ogg")
            
            if not download_url:
                logger.error("No download URL in media response")
                return None
            
            download_response = requests.get(download_url, headers=headers)
            download_response.raise_for_status()
            
            extension = ".ogg"
            if "ogg" in mime_type:
                extension = ".ogg"
            elif "mp4" in mime_type or "m4a" in mime_type:
                extension = ".m4a"
            elif "mpeg" in mime_type or "mp3" in mime_type:
                extension = ".mp3"
            
            with tempfile.NamedTemporaryFile(suffix=extension, delete=False) as temp_file:
                temp_file.write(download_response.content)
                temp_path = temp_file.name
            
            logger.info(f"Downloaded media {media_id} to {temp_path}")
            return temp_path
            
        except Exception as e:
            logger.error(f"Error downloading WhatsApp media: {str(e)}", exc_info=True)
            return None
    
    async def process_incoming_audio(
        self,
        phone_number: str,
        audio_id: str,
        message_id: str,
        business_id: Optional[str] = None
    ) -> Optional[str]:
        """
        Process an incoming WhatsApp audio message and generate a response using the agent.
        
        :param phone_number: Sender's phone number
        :param audio_id: WhatsApp audio media ID
        :param message_id: WhatsApp message ID
        :param business_id: Optional business identifier
        :return: Agent's response text
        """
        audio_path = None
        try:
            self.mark_as_read(message_id, business_id)
            
            audio_path = self.download_whatsapp_media(audio_id, business_id)
            if not audio_path:
                logger.error(f"Failed to download audio for message {message_id}")
                return "I'm sorry, I cannot process the audio. Please try again with a text message."
            
            logger.info(f"Transcribing audio from {phone_number}")
            transcribed_text = await transcribe_audio_file(audio_path)
            logger.info(f"Transcription: {transcribed_text}")
            
            if not transcribed_text or "failed" in transcribed_text.lower() or "error" in transcribed_text.lower():
                return "I'm sorry, I could not understand the audio. Could you please try again or type your message?"
            
            session_id = self.get_or_create_session(phone_number)
            
            logger.info(f"Processing transcribed message from {phone_number}: {transcribed_text}")
            logger.info(f"Using business_id: {business_id}")
            
            human_message = HumanMessage(content=transcribed_text)
            
            result = run_graph(
                messages=[human_message],
                session_id=session_id,
                business_id=business_id
            )
            
            messages = result.get("messages", [])
            if messages:
                last_message = messages[-1]
                if isinstance(last_message, AIMessage):
                    response_text = last_message.content
                    logger.info(f"Generated response for {phone_number}: {response_text[:100]}...")
                    return response_text
                else:
                    logger.warning(f"Last message is not an AI message: {type(last_message)}")
            
            logger.warning("No response generated from agent")
            return None
            
        except Exception as e:
            logger.error(f"Error processing audio from {phone_number}: {str(e)}", exc_info=True)
            return "I'm sorry, there was an error processing your audio message."
        finally:
            if audio_path and os.path.exists(audio_path):
                try:
                    os.unlink(audio_path)
                    logger.info(f"Cleaned up temp audio file: {audio_path}")
                except Exception as e:
                    logger.error(f"Error deleting temp file: {str(e)}")
    
    def process_incoming_message(
        self, 
        phone_number: str, 
        message_text: str, 
        message_id: str,
        business_id: Optional[str] = None
    ) -> Optional[str]:
        """
        Process an incoming WhatsApp message and generate a response using the agent.
        
        :param phone_number: Sender's phone number
        :param message_text: Message text
        :param message_id: WhatsApp message ID
        :param business_id: Optional business identifier
        :return: Agent's response text
        """
        try:
            self.mark_as_read(message_id, business_id)
            
            session_id = self.get_or_create_session(phone_number)
            
            logger.info(f"Processing message from {phone_number}: {message_text}")
            logger.info(f"Using business_id: {business_id}")
            
            human_message = HumanMessage(content=message_text)
            
            result = run_graph(
                messages=[human_message],
                session_id=session_id,
                business_id=business_id
            )
            
            messages = result.get("messages", [])
            if messages:
                last_message = messages[-1]
                if isinstance(last_message, AIMessage):
                    response_text = last_message.content
                    logger.info(f"Generated response for {phone_number}: {response_text[:100]}...")
                    return response_text
                else:
                    logger.warning(f"Last message is not an AI message: {type(last_message)}")
            
            logger.warning("No response generated from agent")
            return None
            
        except Exception as e:
            logger.error(f"Error processing message from {phone_number}: {str(e)}", exc_info=True)
            return None
    
    async def handle_webhook_message(self, webhook_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle incoming webhook message from WhatsApp.
        
        :param webhook_data: Webhook payload
        :return: Processing result
        """
        try:
            
            entry = webhook_data.get("entry", [])
            if not entry:
                return {"success": False, "error": "No entry in webhook"}
            
            changes = entry[0].get("changes", [])
            if not changes:
                return {"success": False, "error": "No changes in entry"}
            
            value = changes[0].get("value", {})
            messages = value.get("messages", [])
            
            if not messages:
                logger.info("Webhook received but no messages (possibly status update)")
                return {"success": True, "message": "No messages to process"}
            
            metadata = value.get("metadata", {})
            phone_number_id = metadata.get("phone_number_id")
            
            business_id = None
            if phone_number_id:
                business = get_business_by_phone_number_id(phone_number_id)
                if business:
                    business_id = business.get("business_id")
                    logger.info(f"Identified business_id: {business_id} from phone_number_id: {phone_number_id}")
                else:
                    logger.warning(f"No business found for phone_number_id: {phone_number_id}, using default")
            else:
                logger.warning("No phone_number_id in webhook metadata, using default business_id")
            
            results = []
            
            for message in messages:
                message_type = message.get("type")
                phone_number = message.get("from")
                message_id = message.get("id")
                
                response = None
                
                if message_type == "text":
                    message_text = message.get("text", {}).get("body")
                    
                    if phone_number and message_text:
                        response = self.process_incoming_message(
                            phone_number=phone_number,
                            message_text=message_text,
                            message_id=message_id,
                            business_id=business_id
                        )
                
                elif message_type == "audio":
                    audio_data = message.get("audio", {})
                    audio_id = audio_data.get("id")
                    
                    if phone_number and audio_id:
                        logger.info(f"Received audio message from {phone_number}, audio_id: {audio_id}")
                        response = await self.process_incoming_audio(
                            phone_number=phone_number,
                            audio_id=audio_id,
                            message_id=message_id,
                            business_id=business_id
                        )
                
                if response:
                    send_result = self.send_message(phone_number, response, business_id)
                    results.append({
                        "phone": phone_number,
                        "type": message_type,
                        "sent": send_result.get("success"),
                        "message_id": send_result.get("message_id")
                    })
                elif phone_number:
                    error_msg = "I'm sorry, there was an error processing your message. Please try again."
                    self.send_message(phone_number, error_msg, business_id)
                    results.append({
                        "phone": phone_number,
                        "type": message_type,
                        "sent": False,
                        "error": "No response from agent"
                    })
            
            return {
                "success": True,
                "processed": len(results),
                "results": results
            }
            
        except Exception as e:
            logger.error(f"Error handling webhook: {str(e)}", exc_info=True)
            return {
                "success": False,
                "error": str(e)
            }

whatsapp_service = WhatsAppService()
