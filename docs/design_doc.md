# Movie Recommendation Agentic System: Short Design Document

## 1. High-Level Architecture Diagram

![Architecture Diagram](langgraph_workflow.png)


## 2. Agent Flow & Design Decisions

### Agent Types
- **Conversation Agent**: Handles user interaction, intent recognition, and dialogue management.
- **Planner Agent**: Decomposes user requests into actionable steps, coordinates sub-agents.
- **Recommendation Agent**: Generates movie recommendations using RAG and user context.

### Flow
1. **User Input**: User interacts via web or CLI.
2. **Conversation Agent**: Parses input, maintains context, and identifies intent.
3. **Planner Agent**: Breaks down complex queries (e.g., "Suggest a movie like Inception but more family-friendly") into subtasks.
4. **Recommendation Agent**: Retrieves relevant movies using RAG, filters, and ranks results.
5. **Response**: Conversation Agent presents recommendations and follows up as needed.

#### Design Rationale
- **Modularity**: Each agent is responsible for a single concern, enabling easier maintenance and extensibility.
- **Coordination**: The Planner Agent allows for complex, multi-step queries and future expansion (e.g., multi-modal recommendations).
- **Separation of Concerns**: RAG and memory are decoupled from dialogue logic, supporting scalability and privacy.

## 3. RAG (Retrieval-Augmented Generation) Details

- **Data Source**: Movie metadata and descriptions from `data/raw/imdb_top_1000.csv` and `movies.csv`.
- **Indexing**: Data ingested and embedded into a vector store (ChromaDB, see `data/chroma_db/`).
- **Retrieval**: User queries are embedded and used to retrieve top-k relevant movies using semantic similarity.
- **Augmentation**: Retrieved movie data is provided as context to the LLM for generating recommendations and explanations.
- **Pipeline**:
  1. Ingest and embed movie data (`rag/ingest.py`, `rag/build_index.py`).
  2. Store embeddings in ChromaDB (`rag/vector_store.py`).
  3. At query time, retrieve relevant movies (`rag/retriever.py`).
  4. Pass retrieved data to LLM for final response (`llm/client.py`).

## 4. Memory Approach

- **What is Stored**:
  - Conversation history (recent turns, user preferences, feedback)
  - Session context (current recommendations, rejected/accepted movies)
  - Temporary agent state (for multi-step queries)
- **Where**: In-memory store (`memory/store.py`), optionally persisted for session continuity.
- **TTL (Time-to-Live)**:
  - Default: Session-based (cleared on session end or after inactivity timeout)
  - Configurable for longer-term personalization (with user consent)
- **Privacy Considerations**:
  - No sensitive personal data is stored by default.
  - All memory is ephemeral unless explicit user opt-in for persistent profiles.
  - Data is not shared externally; only used for improving recommendations within the session.



---

*This document provides a concise overview of the Movie Recommendation Agentic System's architecture, agent flow, RAG pipeline, and memory approach. For further details, see the codebase and README.*
