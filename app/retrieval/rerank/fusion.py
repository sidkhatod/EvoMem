from typing import List, Dict, Any
from collections import defaultdict
import math

class FusionReranker:
    def __init__(self):
        # In a real setup, load BAAI/bge-reranker-v2-m3 here
        # For simplicity in this generated code, we will implement RRF and a placeholder cross-encoder
        pass

    def reciprocal_rank_fusion(self, results_dict: Dict[str, List[Dict[str, Any]]], k: int = 60):
        """
        results_dict: {"vector": [...], "graph": [...], "keyword": [...]}
        """
        scores = defaultdict(float)
        
        for source, results in results_dict.items():
            for rank, item in enumerate(results):
                # item needs to have a unique 'id' or content signature
                doc_id = item.get('id', item.get('payload', {}).get('text', 'unknown'))
                scores[doc_id] += 1.0 / (k + rank + 1)
        
        # Sort by score desc
        sorted_ids = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return sorted_ids[:20] # Top 20 candidate IDs

    def rerank(self, query: str, candidates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Simulate Cross-Encoder scoring.
        """
        # In production:
        # scores = cross_encoder.predict([(query, doc['text']) for doc in candidates])
        
        # Simple mock scoring based on length/keyword overlap for demo
        scored_candidates = []
        for doc in candidates:
            text = doc.get('payload', {}).get('text', '')
            score = 0.0
            if text:
                # Mock score
                score = len(set(query.lower().split()) & set(text.lower().split())) / (len(query.split()) + 1)
            
            doc['rerank_score'] = score
            scored_candidates.append(doc)
            
        return sorted(scored_candidates, key=lambda x: x['rerank_score'], reverse=True)[:5]
