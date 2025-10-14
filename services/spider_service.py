from uuid import uuid4
from services.embeddings import EmbeddingService
from core.connectors.qdrant import QdrantManager
from core.config import settings
from models.qdrant import QdrantVector
import trafilatura
import logging
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

NEWLINE_REGEX = re.compile(r'\\n+')
WHITESPACE_REGEX = re.compile(r'\s+')
BACKSLASH_REGEX = re.compile(r'\\+')
PARAGRAPH_REGEX = re.compile(r'\"')

class SpiderService:
    """Service that orchestrates web scraping and loading into Qdrant."""
    
    def __init__(self):
        self.qdrant_manager = QdrantManager(
            host=settings.qdrant_host,
            api_key=settings.qdrant_api_key,
        )
        self.embedding_service = EmbeddingService()
    
    def scrape_and_load(self, url: str,  company_name: str) -> dict:
        """Scrape website and load content into Qdrant."""
        logger.info(f"Starting scrape for {url}")
        
        # Scrape with trafilatura
        downloaded = trafilatura.fetch_url(url)
        if not downloaded:
            logger.error("Failed to download the webpage")
            return {"success": False, "message": "Failed to download the webpage"}

        raw_page_content = trafilatura.extract(downloaded, include_comments=False, include_tables=False, output_format="json")

        scraped_page_content = NEWLINE_REGEX.sub(' ', raw_page_content)
        scraped_page_content = WHITESPACE_REGEX.sub(' ', scraped_page_content)
        scraped_page_content = BACKSLASH_REGEX.sub('', scraped_page_content)
        scraped_page_content = PARAGRAPH_REGEX.sub('', scraped_page_content).strip()

        if not scraped_page_content:
            logger.error("Failed to extract content from the webpage")
            return {"success": False, "message": "Failed to extract content", "pages": 0}


        logger.info(f"Scraped {len(scraped_page_content)} pages")

        embeddings = self.embedding_service.generate_embedding(scraped_page_content);

        vector_uuid = uuid4()

        vector = [
          QdrantVector(
            id=str(vector_uuid),
            vector=embeddings,
            metadata={
                "url": url,
                "commpany_name": company_name,
            }
        )]

        self.qdrant_manager.insert_embeddings(vector)

        
        return {
            "success": True,
            "message": f"Successfully scraped and loaded {len(scraped_page_content)} pages",
            "vector_uuid" : str(vector_uuid),
            "text": scraped_page_content
        }