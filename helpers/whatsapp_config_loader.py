"""
Helper to load WhatsApp configuration from MongoDB.
"""
from typing import Dict, Any, Optional
import logging
from services.business_information_service import get_business_by_id

logger = logging.getLogger(__name__)


class WhatsAppConfigLoader:
    @staticmethod
    def get_whatsapp_config(business_id: str) -> Optional[Dict[str, Any]]:
        """
        Get WhatsApp configuration for a specific business from MongoDB.
        
        :param business_id: Business identifier
        :return: WhatsApp config dict with 'phone_number_id' and 'token', or None if not found
        """
        try:
            business = get_business_by_id(business_id)
            if business and 'whatsapp_config' in business:
                config = business['whatsapp_config']
                logger.info(f"WhatsApp config loaded for business_id: {business_id}")
                return config
            else:
                logger.warning(f"No WhatsApp config found for business_id: {business_id}")
                return None
        except Exception as e:
            logger.error(f"Error loading WhatsApp config from MongoDB: {e}")
            return None
