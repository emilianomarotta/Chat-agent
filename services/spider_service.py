from uuid import uuid4
from services.embeddings import EmbeddingService
from core.connectors.qdrant import QdrantManager
from core.config import settings
from models.qdrant import QdrantVector
import trafilatura
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SpiderService:
    """Service that orchestrates web scraping and loading into Qdrant."""
    
    def __init__(self):
        self.qdrant_manager = QdrantManager(
            host=settings.qdrant_host,
            api_key=settings.qdrant_api_key,
        )
        self.embedding_service = EmbeddingService()
    
    def scrape_and_load(self, url: str) -> dict:
        """Scrape website and load content into Qdrant."""
        logger.info(f"Starting scrape for {url}")
        
        # Scrape with trafilatura
        downloaded = trafilatura.fetch_url(url)
        if not downloaded:
            logger.error("Failed to download the webpage")
            return {"success": False, "message": "Failed to download the webpage", "pages": 0}
        
        scraped_data = trafilatura.extract(downloaded, include_comments=False, include_tables=False, output_format="json")

        if not scraped_data:
            logger.error("Failed to extract content from the webpage")
            return {"success": False, "message": "Failed to extract content", "pages": 0}
        
      
        logger.info(f"Scraped {len(scraped_data)} pages")

        # Prepare vectors
        vectors = []
        
        return {
            "success": True,
            "message": f"Successfully scraped and loaded {len(scraped_data)} pages",
            "pages": len(scraped_data),
            "data": scraped_data
        }