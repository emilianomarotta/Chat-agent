"""
Load guardrails configuration from YAML files.
Allows modifying guardrails without editing Python code.
"""
from typing import Dict, List, Any
from jinja2 import Template
import logging
from services.business_information_service import get_business_by_id
from typing import Dict, List, Any
from jinja2 import Template
import logging

logger = logging.getLogger(__name__)


class GuardrailConfig:
    def __init__(self, business_id: str):
        self.business_id = business_id
        self._config = None
        self._load_config()

    def _load_config(self) -> None:
        """Load guardrails configuration from MongoDB for a specific business."""
        try:
            business = get_business_by_id(self.business_id)
            if business:
                self._config = business
                logging.info(f"Guardrails configuration loaded from MongoDB for business_id={self.business_id}")
            else:
                self._config = {}
        except Exception as e:
            logging.error(f"Error loading guardrails configuration from MongoDB: {e}")
            self._config = {}

    def reload(self) -> None:
        self._load_config()

    def get_company_name(self) -> str:
        return self._config.get("company_name")
    
    def get_input_guardrail_config(self) -> Dict[str, Any]:
        """Get input guardrail configuration."""
        return self._config.get('input_guardrail', {})
    
    def get_output_guardrail_config(self) -> Dict[str, Any]:
        """Get output guardrail configuration."""
        return self._config.get('output_guardrail', {})
    
    def get_prohibited_keywords(self, guardrail_type: str = 'input') -> List[str]:
        """
        Get the list of prohibited keywords.
        
        Args:
            guardrail_type: 'input' or 'output'
        """
        config_key = f"{guardrail_type}_guardrail"
        config = self._config.get(config_key, {})
        return config.get('prohibited_keywords', config.get('prohibited_patterns', []))
    
    def get_response_message(self, guardrail_type: str = 'input', **extra_vars) -> str:
        """
        Generate the response message using Jinja2.
        
        Args:
            guardrail_type: 'input' or 'output'
            **extra_vars: Additional variables for the template
        """
        config_key = f"{guardrail_type}_guardrail"
        config = self._config.get(config_key, {})
        
        template_str = config.get('response_template', 
                                   "I'm sorry, I can't assist with that.")
        template_vars = config.get('template_variables', {})
        
        all_vars = {**template_vars, **extra_vars}
        
        template = Template(template_str)
        return template.render(**all_vars)
    