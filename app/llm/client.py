import os
import requests
import json
from typing import Optional

class LLMClient:
    def __init__(self, model_name: str = "Qwen/Qwen2.5-72B-Instruct"):
        self.model_name = model_name
        # Check if we are using a local endpoint (e.g., vLLM, Ollama, Llama.cpp)
        self.api_base = os.getenv("LLM_API_BASE", "http://localhost:8000/v1")
        self.api_key = os.getenv("LLM_API_KEY", "EMPTY")

    def generate(self, prompt: str, temperature: float = 0.7, max_tokens: int = 1024) -> str:
        """
        Generates text using an OpenAI-compatible API (standard for local runners)
        """
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        data = {
            "model": self.model_name,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        try:
            response = requests.post(f"{self.api_base}/chat/completions", headers=headers, json=data)
            response.raise_for_status()
            return response.json()['choices'][0]['message']['content']
        except Exception as e:
            print(f"LLM Generation Error: {e}")
            # Mock response for testing without running server
            return f"[MOCK LLM RESPONSE] Processed: {prompt[:50]}..."

    def embed(self, text: str):
        # If the LLM server supports embeddings
        pass
