from uuid import uuid4
from services.embeddings import EmbeddingService
from core.connectors.qdrant import QdrantManager
from core.config import settings
from models.qdrant import QdrantVector
from langchain_text_splitters import RecursiveCharacterTextSplitter
import trafilatura
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SpiderService:
    """Service that orchestrates web scraping and loading into Qdrant."""
    
    def __init__(self):
        self.qdrant_manager = QdrantManager(
            host=settings.qdrant_host,
        )
        self.embedding_service = EmbeddingService()
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", " ", ""]
        )
    
    def scrape_and_load(self, url: str, company_name: str, business_id: str) -> dict:
        """Scrape website and load content into Qdrant."""
        logger.info(f"Starting scrape for {url} with business_id: {business_id}")
        
        downloaded = trafilatura.fetch_url(url)
        if not downloaded:
            logger.error("Failed to download the webpage")
            return {"success": False, "message": "Failed to download the webpage"}

        raw_page_content = trafilatura.extract(downloaded, include_comments=False, include_tables=False, output_format="json")

        if not raw_page_content:
            logger.error("Failed to extract content from the webpage")
            return {"success": False, "message": "Failed to extract content", "pages": 0}

        chunks = self.text_splitter.split_text(raw_page_content)
        logger.info(f"Split content into {len(chunks)} chunks")

        vectors = []
        for i, chunk in enumerate(chunks):
            embedding = self.embedding_service.generate_embedding(chunk)
            metadata = {
                "source": url,
                "company_name": company_name,
                "business_id": business_id,
                "chunk_index": i,
                "text": chunk
            }
            vector = QdrantVector(
                id=str(uuid4()),
                vector=embedding,
                metadata=metadata
            )
            vectors.append(vector)

        self.qdrant_manager.insert_embeddings(vectors)

        
        return {
            "success": True,
            "message": f"Successfully scraped and loaded {len(chunks)} chunks",
            "vector_ids": [vec.id for vec in vectors],
        }