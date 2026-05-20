from typing import List, Dict, Any
from fastembed import TextEmbedding
from app.db.qdrant import QdrantDB

class VectorBase:
    def __init__(self):
        self.db = QdrantDB()
        self.collection_name = "memory_vectors"
        self.embedding_model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
        
        # Ensure collection exists
        self.db.ensure_collection(self.collection_name)

    def embed(self, text: str) -> List[float]:
        return list(self.embedding_model.embed([text]))[0]

    def search(self, query: str, top_k: int = 20) -> List[Dict[str, Any]]:
        vector = self.embed(query)
        results = self.db.search(
            collection_name=self.collection_name,
            vector=vector,
            top_k=top_k,
            with_payload=True
        )
        return [
            {
                "id": hit.id,
                "score": hit.score,
                "payload": hit.payload
            }
            for hit in results
        ]
