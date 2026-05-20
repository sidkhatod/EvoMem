from typing import Dict, Any, Literal
import json
from pydantic import BaseModel
from app.db.memory_repository import MemoryRepository

class EvoDecision(BaseModel):
    relation: Literal["same", "contradict", "refine", "new"]
    confidence_relation: float
    temporal_scope: Literal["long_term", "temporary"]
    override_previous: bool

class EvoEngine:
    def __init__(self, llm_client, vector_retrieval):
        self.llm = llm_client
        self.retrieval = vector_retrieval # Read-only access for comparison
        self.repo = MemoryRepository()   # Write access

    def process_candidate(self, candidate: Dict[str, Any]):
        """
        Decides whether to add, update, or ignore a memory candidate.
        """
        # 1. Retrieve similar memories
        sim_memories = self.retrieval.search(candidate['value'], top_k=3)
        
        # 2. Evaluate relationship
        decision = self._evaluate_relation(candidate, sim_memories)
        
        # 3. Act
        if decision.relation == "same":
            print(f"Reinforcing memory: {candidate['key']}")
            # self.repo.reinforce_memory(...) # To implement
        elif decision.relation == "contradict":
            print(f"Contradiction found. Overriding: {candidate['key']}")
            # self.repo.override_memory(...) # To implement
            # For now, just add new
            self.repo.add_memory(candidate['value'], candidate)
        elif decision.relation == "new":
            print(f"New memory: {candidate['key']}")
            self.repo.add_memory(candidate['value'], candidate)

    def _evaluate_relation(self, candidate, existing_memories) -> EvoDecision:
        if not existing_memories:
            return EvoDecision(relation="new", confidence_relation=1.0, temporal_scope="long_term", override_previous=False)
            
        # In a real system, invoke LLM here to compare
        # Mocking for now
        return EvoDecision(relation="new", confidence_relation=0.9, temporal_scope="long_term", override_previous=False)
