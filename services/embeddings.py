from langchain_ollama import OllamaEmbeddings
from core.config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmbeddingService:
    """Service for generating embeddings using Google's Gemini API."""
    
    def __init__(self):
        self.embeddings = OllamaEmbeddings(model=settings.ollama_model)
    
    def generate_embedding(self, text: str) -> list[float]:
        """Generate embedding for a single text."""
        try:
            embedding = self.embeddings.embed_query(text)
            return embedding
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            raise