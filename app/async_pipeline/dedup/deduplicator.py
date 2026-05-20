from typing import Dict, Any

class Deduplicator:
    def __init__(self, vector_db):
        self.vector_db = vector_db
        self.threshold = 0.95

    def is_duplicate(self, text: str) -> bool:
        results = self.vector_db.search(text, top_k=1)
        if not results:
            return False
            
        top_score = results[0]['score']
        return top_score > self.threshold
