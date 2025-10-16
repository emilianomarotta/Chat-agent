"""
Helper to load contact information from data_config.yaml.
"""
import yaml
from pathlib import Path
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

class ContactConfigLoader:
    @staticmethod
    def get_contact_info() -> Dict[str, Any]:
        """Get contact information from data_config.yaml."""
        project_root = Path(__file__).resolve().parent.parent
        data_config_path = project_root / "constants" / "data_config.yaml"
        try:
            with open(data_config_path, 'r', encoding='utf-8') as f:
                data_config = yaml.safe_load(f)
            return data_config.get('contact_info', {})
        except Exception as e:
            logger.error(f"Error loading contact info from {data_config_path}: {e}")
            return {}
