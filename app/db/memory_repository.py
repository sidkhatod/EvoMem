import uuid
from typing import Dict, Any, List
# Embeddings handled here for write path
from fastembed import TextEmbedding
from qdrant_client.http import models

from app.db.qdrant import QdrantDB
from app.db.neo4j import Neo4jDB

class MemoryRepository:
    def __init__(self):
        self.qdrant = QdrantDB()
        self.neo4j = Neo4jDB()
        self.embedding_model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
        self.vector_collection = "memory_vectors" # Shared config ideally
        
        self.qdrant.ensure_collection(self.vector_collection)

    def _embed(self, text: str) -> List[float]:
        return list(self.embedding_model.embed([text]))[0]

    def add_memory(self, text: str, metadata: Dict[str, Any]):
        """
        Adds memory to both Vector (Qdrant) and Graph (Neo4j) if applicable.
        """
        # 1. Vector Store
        vector = self._embed(text)
        point_id = str(uuid.uuid4())
        
        self.qdrant.upsert(
            collection_name=self.vector_collection,
            points=[
                models.PointStruct(
                    id=point_id,
                    vector=vector,
                    payload={"text": text, **metadata}
                )
            ]
        )
        
        # 2. Graph Store (if structured data is available in metadata)
        if "type" in metadata and "key" in metadata and "value" in metadata:
             # Default scope to 'long_term' if not present
            scope = metadata.get("scope", "long_term") 
            # Default confidence to 1.0 if not present (direct add)
            confidence = metadata.get("confidence_extraction", 1.0)
            
            self.store_graph_memory(
                user_id="user_123", # Placeholder or passed in metadata
                key=metadata["key"],
                value=metadata["value"],
                confidence=confidence,
                scope=scope
            )

    def store_graph_memory(self, user_id: str, key: str, value: str, confidence: float, scope: str):
        query = """
        MERGE (u:User {id: $user_id})
        CREATE (p:Preference {
            key: $key,
            value: $value,
            confidence_initial: $confidence,
            reinforcement_count: 1,
            status: 'active',
            created_at: timestamp(),
            last_used_turn: 0,
            valid_scope: $scope
        })
        CREATE (u)-[:PREFERS]->(p)
        RETURN p
        """
        self.neo4j.run_query(query, {
            "user_id": user_id,
            "key": key,
            "value": value,
            "confidence": confidence,
            "scope": scope
        })
