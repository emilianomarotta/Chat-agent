from typing import Dict, Any
from guardrails import Guard, OnFailAction
from guardrails.validator_base import (
    FailResult,
    PassResult,
    ValidationResult,
    Validator,
    register_validator,
)
from api.helpers.guardrail_config_loader import guardrail_config


@register_validator(name="detect_prohibited_output", data_type="string")
class ProhibitedOutputDetector(Validator):
    """
    Detect prohibited phrases in LLM responses.
    The configuration is loaded dynamically from guardrails_config.yaml.
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._load_config()
    
    def _load_config(self):
        """Load configuration from YAML file."""
        self.prohibited_patterns = guardrail_config.get_prohibited_keywords('output')
        self.response_message = guardrail_config.get_response_message('output')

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


output_guard = Guard(name="output_guard").use(
    ProhibitedOutputDetector(
        on_fail=OnFailAction.FIX
    )
)


