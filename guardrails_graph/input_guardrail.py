from typing import Dict, Any
from guardrails import Guard, OnFailAction
from guardrails.validator_base import (
    FailResult,
    PassResult,
    ValidationResult,
    Validator,
    register_validator,
)

@register_validator(name="detect_sensitive_info", data_type="string")
class SensitiveInfoDetector(Validator):
    """
    Detect keywords like 'competencia', 'rival'
    in user input and raise an error if found (no fix).
    """
    PROHIBITED_KEYWORDS = ["competencia", "rival", "otra empresa", "secreto", "confidencial"]
    GENERIC_FIX = "I'm sorry, I can't answer questions about the competition. Is there anything else I can help you with regarding Sagitta?"
    
    def _validate(
        self,
        value: Any,
        metadata: Dict[str, Any] = {}
    ) -> ValidationResult:
        lower_value = value.lower()
        for keyword in self.PROHIBITED_KEYWORDS:
            if keyword in lower_value:
                return FailResult(
                    error_message=f"Sensitive keyword '{keyword}' detected.",
                    fix_value=self.GENERIC_FIX
                )
        return PassResult()

input_guard = Guard(name="input_guard").use(
    SensitiveInfoDetector(
        on_fail=OnFailAction.FIX
    )
)