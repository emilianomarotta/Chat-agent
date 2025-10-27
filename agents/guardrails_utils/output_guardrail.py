from typing import Dict, Any
from guardrails.validator_base import (
    FailResult,
    PassResult,
    ValidationResult,
    Validator,
    register_validator,
)
from helpers.guardrail_config_loader import GuardrailConfig


@register_validator(name="detect_prohibited_output", data_type="string")
class ProhibitedOutputDetector(Validator):
    """
    Detect prohibited phrases in LLM responses.
    The configuration is loaded dynamically from guardrails_config.yaml.
    """

    def __init__(self, business_id: str, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.business_id = business_id
        self._load_config()

    def _load_config(self):
        """Load configuration from MongoDB for the given business_id."""
        config = GuardrailConfig(self.business_id)
        self.prohibited_patterns = config.get_prohibited_keywords('output')
        self.response_message = config.get_response_message('output')

    def _validate(
        self,
        value: Any,
        metadata: Dict[str, Any] = {}
    ) -> ValidationResult:
        self._load_config()
        
        lower_value = value.lower()
        for pattern in self.prohibited_patterns:
            if pattern in lower_value:
                return FailResult(
                    error_message=f"Prohibited phrase detected in response: '{pattern}'",
                    fix_value=self.response_message
                )
        return PassResult()