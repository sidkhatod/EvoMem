# Long-Form Memory AI System

A production-grade, fully local AI system featuring real-time inference, persistent long-term memory (Graph + Vector), and an asynchronous evolution pipeline.

## Architecture

### 1. Synchronous Inference Loop (LangGraph)
- **Ingress**: Guardrails AI for PII masking and safety.
- **Router**: Qwen 2.5-7B classifies queries (Vector/Graph/Keyword).
- **Retrieval**: Parallel search across Qdrant (Vector), Neo4j (Graph), and BM25 (Keyword).
- **Rerank**: Reciprocal Rank Fusion + BGE-Reranker.
- **Context**: Sliding window + Token budgeting + System rules.
- **LLM**: Qwen 2.5-72B Instruct.

### 2. Async Evolution Pipeline (Kafka)
- **Event Stream**: Kafka captures all turns.
- **Extractor**: Instructor + Qwen 2.5-Coder extracts facts/preferences.
- **EvoEngine**: Evaluates new info against long-term memory (New/Refine/Contradict).
- **Persistence**: Updates Qdrant and Neo4j.

## Setup & Running

### Prerequisites
- Docker & Docker Compose
- NVIDIA GPU with ~48GB+ VRAM (for local 72B model) OR configuration to point to remote endpoint.
- Python 3.10+

### Installation

1. **Clone the repository**
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Start Infrastructure**:
   ```bash
   docker-compose up -d
   ```
   Wait for Qdrant, Neo4j, Redis, Kafka to be healthy.

4. **Environment Configuration**:
   Create a `.env` file if needed (see `docker-compose.yml` for defaults).
   Ensure your LLM backend (Ollama/vLLM) is running if you aren't using the mocked client.

### Usage

**Run Interactive Chat**:
```bash
python main.py
```

**Run Test Script**:
```bash
python test_conversation.py
```

## Project Structure

```
/app
  /ingress       # Guardrails
  /retrieval     # Vector, Graph, Keyword, Rerank, Router
  /context       # Token management
  /llm           # LLM Client
  /async         # Kafka, Extractor, EvoEngine (Memory Evolution)
  /orchestrator  # LangGraph definition
  /db            # Database wrappers (implied in retrieval)
```

## Performance

- Retrieval Target: < 150ms
- Rerank Target: < 100ms
- Total Latency: < 800ms (dependent on LLM inference speed)
