from fastapi import APIRouter, HTTPException
from api.models.spider import ScrapeRequest
from services.spider_service import SpiderService
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/scrape")
async def scrape(request: ScrapeRequest):
    logger.info(f"Received scrape request for URL: {request.url}, company name: {request.commpany_name}, business_id: {request.business_id}")

    try:
        spider_service = SpiderService()
        result = spider_service.scrape_and_load(request.url, request.commpany_name, request.business_id)
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["message"])
        return result
    except Exception as e:
        logger.error(f"Error during scraping: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")
    