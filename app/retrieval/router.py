import json
from typing import Dict, Any, Literal

class RetrievalRouter:
    def __init__(self, llm_client):
        self.llm = llm_client

    def route(self, query: str) -> Dict[str, Any]:
        """
        Classifies query into semantic, factual, keyword, hybrid.
        """
        prompt = f"""
        Analyze the following user query and classify it for retrieval.
        Query: "{query}"
        
        Return JSON only:
        {{
          "intent": "call | schedule | email | general_qa | memory_store | etc",
          "retrieval_type": ["vector" | "graph" | "keyword"],
          "confidence": <float 0-1>
        }}
        """
        
        response = self.llm.generate(prompt, temperature=0.1)
        try:
            # Strip markdown code blocks if present
            clean_response = response.replace("```json", "").replace("```", "").strip()
            return json.loads(clean_response)
        except:
            # Fallback
            return {
                "intent": "general_qa",
                "retrieval_type": ["vector", "keyword"],
                "confidence": 0.5
            }
