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
from rapidfuzz import fuzz


@register_validator(name="detect_sensitive_info", data_type="string")
class SensitiveInfoDetector(Validator):
    """
    Detect keywords on sensitive information in user input.
    Uses fuzzy matching to catch typos and variations.
    The configuration is loaded dynamically from guardrails_config.yaml.
    """
    
    SIMILARITY_THRESHOLD = 85
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._load_config()
    
    def _load_config(self):
        """Load configuration from YAML file."""
        self.prohibited_keywords = guardrail_config.get_prohibited_keywords('input')
        self.response_message = guardrail_config.get_response_message('input')
    
    def _contains_fuzzy_match(self, text: str, keyword: str) -> tuple[bool, str]:
        """
        Check if text contains a fuzzy match of the keyword.
        Returns (match_found, matched_word)
        """
        words = text.lower().split()
        keyword_lower = keyword.lower()
        
        if keyword_lower in text.lower():
            return True, keyword
        
        for word in words:
            clean_word = ''.join(c for c in word if c.isalnum())
            if not clean_word:
                continue
                
            similarity = fuzz.ratio(clean_word, keyword_lower)
            if similarity >= self.SIMILARITY_THRESHOLD:
                return True, word
        
        return False, ""
    
    def _validate(
        self,
        value: Any,
        metadata: Dict[str, Any] = {}
    ) -> ValidationResult:
        self._load_config()
        
        for keyword in self.prohibited_keywords:
            match_found, matched_word = self._contains_fuzzy_match(value, keyword)
            if match_found:
                return FailResult(
                    error_message=f"Sensitive keyword detected: '{matched_word}' (similar to '{keyword}').",
                    fix_value=self.response_message
                )
        return PassResult()


input_guard = Guard(name="input_guard").use(
    SensitiveInfoDetector(
        on_fail=OnFailAction.FIX
    )
)