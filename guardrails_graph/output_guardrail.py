from typing import Dict, Any
from guardrails import Guard, OnFailAction
from guardrails.validator_base import (
    FailResult,
    PassResult,
    ValidationResult,
    Validator,
    register_validator,
)

@register_validator(name="detect_prohibited_output", data_type="string")
class ProhibitedOutputDetector(Validator):
    """
    Detect phrases like 'no puedo ayudarte', 'no tengo información'
    in the LLM's response and raise an error if found (no fix).
    """
    PROHIBITED_PHRASES = [
        "no puedo ayudarte", 
        "no tengo información", 
        "como modelo de lenguaje", 
        "no tengo acceso a internet"
    ]
    GENERIC_FIX = "I'm sorry, I can't provide information on that topic. Would you like to know something about Sagitta or its services?"


    def _validate(
        self,
        value: Any,
        metadata: Dict[str, Any] = {}
    ) -> ValidationResult:
        lower_value = value.lower()
        for phrase in self.PROHIBITED_PHRASES:
            if phrase in lower_value:
                return FailResult(
                    error_message=f"Prohibited phrase detected in response: '{phrase}'",
                    fix_value=self.GENERIC_FIX
                )
        return PassResult()

output_guard = Guard(name="output_guard").use(
    ProhibitedOutputDetector(
        on_fail=OnFailAction.FIX
    )
)


