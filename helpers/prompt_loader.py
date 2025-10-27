"""
Loader for loading and rendering Jinja2 prompts from constants/prompts.py and configuration data.
"""

from services.business_information_service import get_business_by_id
from constants.prompts import ASSISTANT_PROMPT
import logging

class PromptLoader:
    @staticmethod
    def load_prompt(business_id: str, conversation_summary: str = None) -> str:
        """Load and render the main prompt using data from MongoDB for a specific business."""
        logger = logging.getLogger(__name__)
        logger.info(f"[PromptLoader] Loading prompt for business_id: {business_id}")
        try:
            data_config = get_business_by_id(business_id) or {}
            logger.info(f"[PromptLoader] Data loaded from MongoDB: {data_config}")
        except Exception as e:
            logger.error(f"[PromptLoader] Error loading data for business_id {business_id}: {e}")
            data_config = {}
        return ASSISTANT_PROMPT.render(
            company_name=data_config.get("company_name", ""),
            company_description=data_config.get("company_description", ""),
            agent_name=data_config.get("agent_name", ""),
            contact_info=data_config.get("contact_info", {}),
            conversation_summary=conversation_summary
        )
