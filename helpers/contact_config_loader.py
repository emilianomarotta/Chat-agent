"""
Helper to load contact information from data_config.yaml.
"""
from typing import Dict, Any
import logging
from services.business_information_service import get_business_by_id

logger = logging.getLogger(__name__)

class ContactConfigLoader:
    @staticmethod
    def get_contact_info(business_id: str) -> Dict[str, Any]:
        """Get contact information for a specific business from MongoDB."""
        try:
            business = get_business_by_id(business_id)
            if business:
                return business.get('contact_info', {})
            return {}
        except Exception as e:
            logger.error(f"Error loading contact info from MongoDB: {e}")
            return {}
