import yaml
from pathlib import Path


def load_send_user_contact_mode():
    """Load the 'send_user_contact' mode from data_config.yaml."""
    try:
        config_path = Path(__file__).resolve().parent.parent / "constants" / "data_config.yaml"
        with open(config_path, 'r', encoding='utf-8') as f:
            data_config = yaml.safe_load(f)
        return data_config.get('send_user_contact', "")
    except Exception:
        return ""
        