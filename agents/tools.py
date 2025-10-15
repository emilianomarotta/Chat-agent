import trafilatura
import logging
from langchain_core.tools import tool
from services.embeddings import EmbeddingService
from core.connectors.qdrant import QdrantManager
from core.config import settings

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

@tool
def get_contact_info() -> str:
    """Bring the contact information of the company (phone, email, address)."""
    return "The contact information is: Phone: 123-456-7890, Email: info@example.com, Address: 123 AI Blvd, Tech City."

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

TOOLS = [get_contact_info, rag_page_info]
