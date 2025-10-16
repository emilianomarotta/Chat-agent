"""
Load guardrails configuration from YAML files.
Allows modifying guardrails without editing Python code.
"""
import yaml
from pathlib import Path
from typing import Dict, List, Any
from jinja2 import Template
import logging

logger = logging.getLogger(__name__)


class GuardrailConfig:
    def get_company_name(self) -> str:
        """Get the company name from the config file."""
        return self._config.get("company_name")
    """Class to load and manage guardrails configurations from YAML."""
    
    def __init__(self, config_path: str = None):
        if config_path is None:
            config_path = Path(__file__).parent.parent / "constants" / "data_config.yaml"
        
        self.config_path = Path(config_path)
        self._config = None
        self._load_config()
    
    def _load_config(self) -> None:
        """Load guardrails configuration from YAML file."""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self._config = yaml.safe_load(f)
            logger.info(f"Guardrails configuration loaded from {self.config_path}")
        except Exception as e:
            logger.error(f"Error loading guardrails configuration: {e}")
            self._config = {}
    
    def reload(self) -> None:
        """Reload configuration from file."""
        self._load_config()
    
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
    



guardrail_config = GuardrailConfig()
