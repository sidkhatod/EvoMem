import re
from typing import Optional
# from guardrails import Guard
# from guardrails.hub import RegexMatch, PIIMasking

class IngressGuard:
    def __init__(self):
        # Initialize basic guardrails
        # In a real scenario, we would define a Pydantic model or Rail spec
        # Here we manually implement the requested functionality for simplicity and speed
        pass

    def clean_input(self, text: str) -> str:
        """
        Applies regex filtering and PII masking.
        """
        if not text:
            return ""

        # 1. Regex Filtering (e.g., remove shell injection attempts or specific patterns)
        # Simple example: remove non-printable characters
        cleaned = re.sub(r'[^\x20-\x7E\n\t]', '', text)

        # 2. PII Masking (Placeholder implementation if library models not downloaded)
        # Ideally: use Guard().use(PIIMasking, ...)
        # implementing simple heuristic for demo purposes due to potential local limitations
        # accessing external models for PII
        
        # Simple email masking
        cleaned = re.sub(r'[\w\.-]+@[\w\.-]+\.\w+', '[EMAIL]', cleaned)
        
        # Simple phone masking (US)
        cleaned = re.sub(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', '[PHONE]', cleaned)

        return cleaned.strip()

    def validate(self, text: str) -> bool:
        """
        Validates input length and basic safety.
        """
        if len(text) > 10000: # Max char limit
            return False
        return True
