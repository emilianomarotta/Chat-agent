"""
Loader for loading and rendering Jinja2 prompts from constants/prompts.py and configuration data.
"""
from constants.prompts import ASSISTANT_PROMPT
import yaml
from pathlib import Path

class PromptLoader:
    @staticmethod
    def load_prompt(conversation_summary: str = None) -> str:
        """Load and render the main prompt using data from data_config.yaml, without hardcoded values."""
        config_path = Path(__file__).resolve().parent.parent / "constants" / "data_config.yaml"
        with open(config_path, 'r', encoding='utf-8') as f:
            data_config = yaml.safe_load(f)
        return ASSISTANT_PROMPT.render(
            company_name=data_config.get("company_name", ""),
            company_description=data_config.get("company_description", ""),
            agent_name=data_config.get("agent_name", ""),
            contact_info=data_config.get("contact_info", {}),
            conversation_summary=conversation_summary
        )
