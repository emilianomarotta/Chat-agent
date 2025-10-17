import logging
from langchain_core.tools import tool
from services.embeddings import EmbeddingService
from core.connectors.qdrant import QdrantManager
from helpers.contact_config_loader import ContactConfigLoader
from core.config import settings

from services.contact_email_service import get_gmail_config, build_contact_email, send_email
from services.contact_whatsapp_service import send_whatsapp_message
from helpers.contact_mode_loader import load_send_user_contact_mode

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

@tool
def get_contact_info() -> str:
    """Bring the contact information of the company (phone, email, address) from data_config.yaml."""
    contact = ContactConfigLoader.get_contact_info()
    if not contact:
        return "Contact information is not available."
    parts = []
    if 'phone' in contact:
        parts.append(f"Phone: {contact['phone']}")
    if 'email' in contact:
        parts.append(f"Email: {contact['email']}")
    if 'address' in contact:
        parts.append(f"Address: {contact['address']}")
    return "The contact information is: " + ", ".join(parts)

@tool
def rag_page_info(query: str) -> str:
    """Search and return relevant information from qdrant"""
    qdrant_manager = QdrantManager(
        host=settings.qdrant_host,
        api_key=settings.qdrant_api_key,
    )
    embedding_service = EmbeddingService()

    logger.info(f"Searching for relevant information for query: {query}")

    query_embedding = embedding_service.generate_embedding(query)
    results = qdrant_manager.query_embeddings(
        query_vector=query_embedding,
        top_k=3
    )
    if not results:
        return "No relevant information found."
    
    logger.info(f"Found {len(results)} relevant documents.\n")

    response = f"Found {len(results)} relevant documents:\n"
    for res in results:
        response += f"- {res.metadata.get('text', 'No text available')}\n"
        logger.info(f"Found chunk: {res.metadata.get('text', 'No text available')}\n")

    logger.info(f"Response: {response}")
    return response

@tool
def send_contact_request(user_name: str, user_email: str = None, user_phone: str = None, reason: str = None) -> str:
    """Send the user's contact request using the configured method (email, whatsapp, etc)."""
    mode = load_send_user_contact_mode().lower()
    if mode == "email":
        config = get_gmail_config()
        if not config:
            return "Email configuration is missing. Please check environment variables."
        msg = build_contact_email(user_name, user_email, user_phone, reason, config['sender'], config['receiver'])
        success, error = send_email(msg, config)
        if success:
            return "Your contact request has been sent successfully. The company will reach out to you soon."
        else:
            return f"Failed to send contact request: {error}"
    elif mode == "whatsapp":
        user_data = {"name": user_name}
        if user_email:
            user_data["email"] = user_email
        if user_phone:
            user_data["phone"] = user_phone
        if reason:
            user_data["reason"] = reason
        response = send_whatsapp_message(user_data)
        if response.get("messages"):
            return "Your contact request has been sent successfully via WhatsApp. The company will reach out to you soon."
        else:
            return f"Failed to send WhatsApp contact request: {response}"
    else:
        return f"Contact method '{mode}' is not supported."

TOOLS = [get_contact_info, rag_page_info, send_contact_request]