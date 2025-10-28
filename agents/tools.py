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
def get_contact_info(business_id=None, tool=None, answer=None, **kwargs):
    """Bring the contact information of the company (phone, email, address) from data_config.yaml. Modified 'tool' field from state."""
    tool = "get_contact_info"
    logger.info(f"[get_contact_info] business_id received: {business_id}")
    contact = ContactConfigLoader.get_contact_info(business_id)
    logger.info(f"[get_contact_info] contact_info query result: {contact}")
    if not contact:
        answer = f"Contact information is not available for business_id: {business_id}."
    else:
        parts = []
        if 'phone' in contact:
            parts.append(f"Phone: {contact['phone']}")
        if 'email' in contact:
            parts.append(f"Email: {contact['email']}")
        if 'address' in contact:
            parts.append(f"Address: {contact['address']}")
        answer = "The contact information is: " + ", ".join(parts)
    return {"tool": tool, "answer": answer, **kwargs}

@tool
def rag_page_info(business_id=None, query=None, tool=None, answer=None, **kwargs):
    """Search and return relevant information from qdrant. Modified the 'tool' field from state."""
    tool = "rag_page_info"
    if query is None:
        answer = "No query provided."
        return {"tool": tool, "answer": answer, **kwargs}
    qdrant_manager = QdrantManager(
        host=settings.qdrant_host,
    )
    embedding_service = EmbeddingService()
    logger.info(f"Searching for relevant information for query: {query}")
    query_embedding = embedding_service.generate_embedding(query)
    results = qdrant_manager.query_embeddings(
        query_vector=query_embedding,
        top_k=3
    )
    filtered_results = [res for res in results if res.metadata.get('business_id') == business_id]
    if not filtered_results:
        answer = "No relevant information found for this business_id."
        return {"tool": tool, "answer": answer, **kwargs}
    logger.info(f"Found {len(filtered_results)} relevant documents for business_id {business_id}.\n")
    response = f"Found {len(filtered_results)} relevant documents for this business_id:\n"
    for res in filtered_results:
        response += f"- {res.metadata.get('text', 'No text available')}\n"
        logger.info(f"Found chunk: {res.metadata.get('text', 'No text available')}\n")
    logger.info(f"Response: {response}")
    answer = response
    return {"tool": tool, "answer": answer, **kwargs}

@tool
def send_contact_request(user_name=None, user_email=None, user_phone=None, reason=None, tool=None, answer=None, business_id=None, **kwargs):
    """Send the user's contact request using the configured method (email, whatsapp, etc). Modified the 'tool' field from state."""
    tool = "send_contact_request"
    mode = load_send_user_contact_mode(business_id).lower()
    if mode == "email":
        config = get_gmail_config()
        if not config:
            answer = "Email configuration is missing. Please check environment variables."
            return {"tool": tool, "answer": answer, **kwargs}
        msg = build_contact_email(user_name, user_email, user_phone, reason, config['sender'], config['receiver'])
        success, error = send_email(msg, config)
        if success:
            answer = "Your contact request has been sent successfully. The company will reach out to you soon."
        else:
            answer = f"Failed to send contact request: {error}"
        return {"tool": tool, "answer": answer, **kwargs}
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
            answer = "Your contact request has been sent successfully via WhatsApp. The company will reach out to you soon."
        else:
            answer = f"Failed to send WhatsApp contact request: {response}"
        return {"tool": tool, "answer": answer, **kwargs}
    else:
        answer = f"Contact method '{mode}' is not supported."
        return {"tool": tool, "answer": answer, **kwargs}

TOOLS = [get_contact_info, rag_page_info, send_contact_request]