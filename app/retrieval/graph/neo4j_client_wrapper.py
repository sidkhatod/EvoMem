from typing import List, Dict, Any
from app.db.neo4j import Neo4jDB

class GraphBase:
    def __init__(self):
        self.db = Neo4jDB()

    def search_graph(self, user_id: str, keywords: List[str]) -> List[Dict[str, Any]]:
        query = """
        MATCH (u:User {id: $user_id})-[:PREFERS]->(p:Preference)
        WHERE p.status = 'active'
        AND any(word IN $keywords WHERE toLower(p.key) CONTAINS toLower(word) OR toLower(p.value) CONTAINS toLower(word))
        RETURN p
        LIMIT 20
        """
        return self.db.run_query(query, {"user_id": user_id, "keywords": keywords})
