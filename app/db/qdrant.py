import os
from typing import List, Dict, Any, Optional
from qdrant_client import QdrantClient
from qdrant_client.http import models

class QdrantDB:
    def __init__(self):
        self.host = os.getenv("QDRANT_HOST", "localhost")
        self.port = int(os.getenv("QDRANT_PORT", 6333))
        self.client = QdrantClient(host=self.host, port=self.port)

    def ensure_collection(self, collection_name: str, vector_size: int = 384):
        try:
            self.client.get_collection(collection_name)
        except Exception:
            self.client.create_collection(
                collection_name=collection_name,
                vectors_config=models.VectorParams(
                    size=vector_size,
                    distance=models.Distance.COSINE
                ),
                quantization_config=models.BinaryQuantization(
                    binary=models.BinaryQuantizationConfig(
                        always_ram=True
                    )
                )
            )

    def upsert(self, collection_name: str, points: List[models.PointStruct]):
        self.client.upsert(
            collection_name=collection_name,
            points=points
        )

    def search(self, collection_name: str, vector: List[float], top_k: int = 20, with_payload: bool = True) -> List[Any]:
        return self.client.search(
            collection_name=collection_name,
            query_vector=vector,
            limit=top_k,
            with_payload=with_payload
        )
