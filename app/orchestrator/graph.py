from typing import TypedDict, List, Dict, Any, Annotated
from langgraph.graph import StateGraph, END
import operator

# Import our components (assumed available in path)
from app.ingress.guardrails import IngressGuard
from app.retrieval.router import RetrievalRouter
from app.retrieval.vector.qdrant_client_wrapper import VectorBase
from app.retrieval.graph.neo4j_client_wrapper import GraphBase
from app.retrieval.keyword.bm25 import KeywordSearch
from app.retrieval.rerank.fusion import FusionReranker
from app.context.manager import ContextManager
from app.llm.client import LLMClient
from app.async_pipeline.kafka_consumer import EventStream

class AgentState(TypedDict):
    query: str
    cleaned_query: str
    router_decision: Dict[str, Any]
    retrieved_docs: Annotated[List[Dict[str, Any]], operator.add]
    reranked_docs: List[Dict[str, Any]]
    context: str
    response: str
    history: List[Dict[str, str]]

class Orchestrator:
    def __init__(self):
        # Initialize components
        self.guard = IngressGuard()
        self.llm_client = LLMClient()
        self.router = RetrievalRouter(self.llm_client)
        self.vector_db = VectorBase()
        self.graph_db = GraphBase()
        self.keyword_db = KeywordSearch()
        self.reranker = FusionReranker()
        self.context_manager = ContextManager()
        self.event_stream = EventStream()

        # Build graph
        self.workflow = self._build_graph()

    def _build_graph(self):
        workflow = StateGraph(AgentState)

        # Nodes
        workflow.add_node("ingress", self.ingress_node)
        workflow.add_node("router", self.router_node)
        workflow.add_node("retrieve_vector", self.retrieve_vector_node)
        workflow.add_node("retrieve_graph", self.retrieve_graph_node)
        workflow.add_node("retrieve_keyword", self.retrieve_keyword_node)
        workflow.add_node("rerank", self.rerank_node)
        workflow.add_node("context_build", self.context_node)
        workflow.add_node("generate", self.generate_node)
        workflow.add_node("async_trigger", self.async_trigger_node)

        # Edges
        workflow.set_entry_point("ingress")
        workflow.add_edge("ingress", "router")
        
        # Parallel retrieval
        workflow.add_edge("router", "retrieve_vector")
        workflow.add_edge("router", "retrieve_graph")
        workflow.add_edge("router", "retrieve_keyword")
        
        # Fan-in to rerank
        workflow.add_edge("retrieve_vector", "rerank")
        workflow.add_edge("retrieve_graph", "rerank")
        workflow.add_edge("retrieve_keyword", "rerank")
        
        workflow.add_edge("rerank", "context_build")
        workflow.add_edge("context_build", "generate")
        workflow.add_edge("generate", "async_trigger")
        workflow.add_edge("async_trigger", END)

        return workflow.compile()

    # Node Functions
    def ingress_node(self, state: AgentState):
        cleaned = self.guard.clean_input(state["query"])
        return {"cleaned_query": cleaned}

    def router_node(self, state: AgentState):
        decision = self.router.route(state["cleaned_query"])
        return {"router_decision": decision}

    def retrieve_vector_node(self, state: AgentState):
        # Check router decision if we should skip
        if "vector" not in state["router_decision"].get("retrieval_type", []):
            return {"retrieved_docs": []}
        return {"retrieved_docs": self.vector_db.search(state["cleaned_query"])}

    def retrieve_graph_node(self, state: AgentState):
        if "graph" not in state["router_decision"].get("retrieval_type", []):
            return {"retrieved_docs": []}
        # Extract keywords for graph search (simplified)
        keywords = state["cleaned_query"].split() 
        return {"retrieved_docs": self.graph_db.search_graph("user_123", keywords)}

    def retrieve_keyword_node(self, state: AgentState):
        if "keyword" not in state["router_decision"].get("retrieval_type", []):
            return {"retrieved_docs": []}
        return {"retrieved_docs": self.keyword_db.search(state["cleaned_query"])}

    def rerank_node(self, state: AgentState):
        # We need to deduplicate retrieved docs first? 
        # RRF handles ranking.
        # Format for RRF: {"vector": [...], ...}
        # Since we just appended everything to retrieved_docs in parallel, we need to separate them if we want weighted RRF
        # But for simplicity, we pass all to reranker
        reranked = self.reranker.rerank(state["cleaned_query"], state["retrieved_docs"])
        return {"reranked_docs": reranked}

    def context_node(self, state: AgentState):
        # Needs STM history from somewhere (passed in state or managed externally)
        context = self.context_manager.construct_context(
            state["cleaned_query"], 
            state.get("history", []), 
            state["reranked_docs"], 
            "You are a helpful assistant with long-term memory."
        )
        return {"context": context}

    def generate_node(self, state: AgentState):
        prompt = f"{state['context']}\n\nUser: {state['cleaned_query']}\nAssistant:"
        response = self.llm_client.generate(prompt)
        return {"response": response}

    def async_trigger_node(self, state: AgentState):
        # Send to Kafka
        payload = {
            "user_input": state["cleaned_query"],
            "assistant_response": state["response"],
            "turn_id": "turn_123" # Generate ID
        }
        self.event_stream.produce("conversation_turn", payload)
        return {}

    def run(self, input_text: str, history: List[Dict[str, str]] = []):
        initial_state = {"query": input_text, "history": history, "retrieved_docs": []}
        return self.workflow.invoke(initial_state)
