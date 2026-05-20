from typing import List, Literal, Optional
from pydantic import BaseModel, Field
import instructor
from openai import OpenAI
import os

# Pydantic Models for Extraction
class MemoryCandidate(BaseModel):
    type: Literal["preference", "fact", "commitment", "constraint"]
    key: str
    value: str
    scope: Literal["long_term", "temporary"]
    confidence_extraction: float

class ExtractionResult(BaseModel):
    memory_candidates: List[MemoryCandidate]
    confidence_overall: float

class Extractor:
    def __init__(self):
        # Using Instructor with OpenAI-compatible local client
        base_url = os.getenv("LLM_API_BASE", "http://localhost:8000/v1")
        api_key = os.getenv("LLM_API_KEY", "EMPTY")
        
        self.client = instructor.patch(
            OpenAI(
                base_url=base_url,
                api_key=api_key,
            ),
            mode=instructor.Mode.JSON
        )

    def extract(self, text: str) -> ExtractionResult:
        """
        Extracts memory candidates from user text.
        """
        return self.client.chat.completions.create(
            model="Qwen/Qwen2.5-Coder-32B-Instruct", # Or whatever is running
            response_model=ExtractionResult,
            messages=[
                {"role": "system", "content": "Extract potential memories from the user input."},
                {"role": "user", "content": text}
            ],
            temperature=0.0
        )
