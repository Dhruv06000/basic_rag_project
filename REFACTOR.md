# Basic-Local-RAG: Refactoring Plan

## 1. Project Overview

**Project name:** Basic-Local-RAG

**Goal:** Refactor the existing Basic RAG project into a clean, modular, locally running RAG application using pure Python.

The project demonstrates the fundamental RAG workflow:

1. Load local text documents.
2. Split documents into manageable chunks.
3. Generate embeddings locally.
4. Store and persist embeddings using FAISS.
5. Retrieve relevant chunks for a user query.
6. Build context from retrieved chunks.
7. Generate an answer using a locally running LLM.
8. Return the answer with source references.

The primary objective is a small, understandable, maintainable RAG project, not a framework.

## 2. Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.11 |
| Document format | TXT |
| Embedding model | `all-MiniLM-L6-v2` (Sentence Transformers) |
| Vector database | FAISS `IndexFlatIP` |
| Similarity | Cosine similarity via normalized embeddings |
| Local LLM runtime | Ollama |
| Generation model | `qwen2.5:3b` |
| LLM integration | Ollama Python package |
| Testing | Pytest |
| Interface | CLI (`argparse`) |

### Local execution

- Embeddings, vector search and generation all run locally.
- No external LLM API is required.
- After dependencies and models are downloaded, the app runs without an internet connection.

## 3. Project Scope

### Included

- TXT document ingestion
- Configurable chunking with overlap
- Source metadata preservation
- Local embedding generation
- FAISS indexing and persistence
- Semantic retrieval
- Context construction
- Local LLM generation through Ollama
- Source attribution
- Insufficient-context handling
- Basic error handling and validation
- Unit and integration tests
- CLI interface

### Not included

- LangChain or LangGraph
- Agent workflows
- Hybrid retrieval
- Reranking
- Query rewriting
- Conversational memory
- DeepEval or advanced evaluation frameworks
- Streamlit or web interface
- Cloud LLM APIs
- Distributed vector databases
- PDF, DOCX or other document formats

## 4. Architecture Decisions

| Decision | Reason |
|---|---|
| Three groups: indexing (offline), retrieval (per query), generation (per query) | Indexing runs once when documents change; retrieval and generation run on every question |
| Embedder and vector store are separate modules | The store can be tested with fake vectors without loading the embedding model |
| Single CLI entry point `main.py` with `index` and `ask` subcommands | Replaces `index.py` and `query.py`; no extra dependencies |
| `indexer.py` holds the build workflow | Keeps `rag_pipeline.py` query-only and `main.py` free of RAG logic |
| Flat `src/` layout | One file per subfolder added import clutter at this size |
| No auto-indexing when the index is missing | Hidden, expensive side effects are avoided; the user gets a clear error instead |
| Chunk size 200 words, overlap 40 words | Keeps chunks within the ~256-token limit of `all-MiniLM-L6-v2` |
| `chunks.json` instead of pickle | Readable, safe to load, easy to inspect |
| Paths built from `Path(__file__)` | Works from any working directory |

## 5. Directory Structure

```text
basic-local-rag/
│
├── knowledge_base/              # original TXT files (never modified)
│   ├── document_1.txt
│   └── ...
│
├── data/
│   └── processed/               # generated, git-ignored
│       ├── index.faiss
│       └── chunks.json
│
├── src/
│   ├── __init__.py
│   ├── config.py                # paths, model names, chunk size/overlap, top_k
│   │
│   │   # Indexing (offline)
│   ├── loader.py                # read TXT files -> documents with metadata
│   ├── chunker.py               # documents -> chunks with IDs and metadata
│   ├── embedder.py              # text -> normalized vectors (lazy model loading)
│   ├── vector_store.py          # FAISS build / save / load / search
│   ├── indexer.py               # build_index(): loader -> chunker -> embedder -> store
│   │
│   │   # Retrieval (per query)
│   ├── retriever.py             # query -> top-k chunks with scores
│   │
│   │   # Generation (per query)
│   ├── context_builder.py       # retrieved chunks -> formatted context string
│   ├── generator.py             # Ollama call with grounded prompt
│   │
│   └── rag_pipeline.py          # ask(): retrieve -> build context -> generate -> answer + sources
│
├── tests/
│   ├── test_loader.py
│   ├── test_chunker.py
│   ├── test_embedder.py
│   ├── test_vector_store.py
│   ├── test_retriever.py
│   ├── test_context_builder.py
│   ├── test_generator.py        # Ollama mocked
│   └── test_pipeline.py
│
├── main.py                      # CLI: `index` and `ask` subcommands
├── pytest.ini
├── requirements.txt
├── .gitignore
├── README.md
├── REFACTOR.md
└── PROJECT_STATE.md
```

### Directory responsibilities

- **`knowledge_base/`**: original TXT documents. The indexing process must never modify them.
- **`data/processed/`**: generated artifacts, reproducible by running `python main.py index`.
  - `index.faiss`: persisted FAISS index
  - `chunks.json`: chunk text, IDs and source metadata
- **`src/`**: the RAG implementation, separated by responsibility.
- **`tests/`**: unit and integration tests.
- **`main.py`**: the only CLI entry point.

### Dependency rules

- `loader`, `chunker`, `context_builder` and `config` have no heavy dependencies.
- `embedder` is the only module that touches Sentence Transformers.
- `vector_store` is the only module that touches FAISS.
- `generator` is the only module that touches Ollama.
- `rag_pipeline` depends on the retriever, context builder and generator, but never on the loader or chunker.
- No module loads models or files at import time.

## 6. Component Responsibilities

### 6.1 Loader: `src/loader.py`
- Read `.txt` files from `knowledge_base/` in sorted order.
- Preserve the filename as `metadata["source"]`.
- Raise `FileNotFoundError` for a missing folder; skip empty or non-UTF-8 files with a warning; raise `ValueError` if no usable documents remain.

```python
{"content": "Document text...", "metadata": {"source": "document_1.txt"}}
```

### 6.2 Chunker: `src/chunker.py`
- Split text into chunks of exactly `chunk_size` words, stepping by `chunk_size - overlap`.
- Preserve a copy of the source metadata on every chunk.
- Generate unique, stable chunk IDs across all documents.
- Validate `chunk_size > 0` and `0 <= overlap < chunk_size`.
- Avoid a tiny trailing chunk made only of overlap words.

```python
{"chunk_id": "chunk_001", "text": "...", "metadata": {"source": "document_1.txt"}}
```

### 6.3 Embedder: `src/embedder.py`
- Load `all-MiniLM-L6-v2` lazily (not at import).
- Embed documents and queries with normalized output.
- Keep document and query embedding dimensions consistent.

### 6.4 Vector Store: `src/vector_store.py`
- Create a FAISS `IndexFlatIP` index and add normalized embeddings.
- Save and load the index; save and load `chunks.json`.
- Keep FAISS vector positions aligned with chunk metadata.
- Validate dimensions and index/chunk count consistency.

### 6.5 Indexer: `src/indexer.py`
- `build_index()` runs loader → chunker → embedder → store and writes the artifacts.
- Never modifies the source documents.

### 6.6 Retriever: `src/retrieval`-equivalent `src/retriever.py`
- Accept a query, embed it, and search the store.
- Support configurable `top_k`.
- Return chunk text, chunk ID, source metadata and similarity score.
- Handle invalid `top_k`, empty indexes and missing artifacts.

### 6.7 Context Builder: `src/context_builder.py`
- Format retrieved chunks with chunk ID and source.
- Handle empty retrieval results.

```text
[CHUNK]
Chunk ID: chunk_001
Source: document_1.txt

Content:
Machine learning is a branch of artificial intelligence...
[END CHUNK]
```

### 6.8 Generator: `src/generator.py`
- Call Ollama with `qwen2.5:3b`.
- Answer only from the supplied context; do not fabricate sources.
- Handle insufficient context, Ollama connection errors and generation errors (raise real errors, never return fake answers).
- Do not perform retrieval or document loading.

### 6.9 RAG Pipeline: `src/rag_pipeline.py`
- Query-only orchestration: retrieve → build context → generate.
- Return the answer and source references.
- Orchestrate components without duplicating their logic.

### 6.10 Config: `src/config.py`
- Central place for paths, model names, chunk settings, retrieval settings and Ollama settings.

### 6.11 CLI: `main.py`
- `python main.py index` builds the index.
- `python main.py ask "question"` answers a question.
- Argument parsing and printing only; no RAG logic.

## 7. Data Flow

### Indexing workflow

```text
knowledge_base/ -> Loader -> Chunker -> Embedder -> Vector Store
                                                        |
                                          +-------------+-------------+
                                          v                           v
                                     index.faiss                 chunks.json
                                          (both in data/processed/)
```

### Query workflow

```text
User Question -> Query Embedding -> FAISS Search -> Retrieved Chunks
              -> Context Builder -> Ollama (qwen2.5:3b) -> Answer + Sources
```

## 8. Refactoring Roadmap

### Milestone 0: Environment and project preparation (DONE)
- [x] Inspect the existing project
- [x] Create a refactoring branch
- [x] Verify Python environment and dependencies
- [x] Install Ollama and pull `qwen2.5:3b`
- [x] Verify the model generates a response
- [x] Check GPU/CPU utilization (100% GPU, 2.2 GB)
- [x] Create the project skeleton, `config.py`, `pytest.ini`, `.gitignore`

### Milestone 1: Loader and chunker (DONE)
- [x] Implement `loader.py` with validation
- [x] Implement `chunker.py` (correct overlap, metadata, stable IDs, validation)
- [x] Tests for both

### Milestone 2: Embeddings, FAISS and indexing
- [ ] Implement `embedder.py` (lazy loading, normalization)
- [ ] Implement `vector_store.py` (`IndexFlatIP`, save/load, alignment checks)
- [ ] Implement `indexer.py` and `main.py index`
- [ ] Tests; verify artifacts load after restart

### Milestone 3: Retrieval and context
- [ ] Implement `retriever.py` with validation
- [ ] Implement `context_builder.py`
- [ ] Tests

### Milestone 4: Local LLM integration
- [ ] Implement `generator.py` with Ollama
- [ ] Context-grounded prompt and insufficient-context handling
- [ ] Ollama connection and generation error handling
- [ ] Tests with mocked Ollama
- [ ] Confirm the Gemini dependency is gone

### Milestone 5: Pipeline and CLI
- [ ] Implement `rag_pipeline.py`
- [ ] Implement `main.py ask`
- [ ] Return source references with answers
- [ ] Verify querying works after restarting the application

### Milestone 6: Testing and GitHub readiness
- [ ] End-to-end pipeline test
- [ ] Update `requirements.txt` and `.gitignore`
- [ ] Write a clean README
- [ ] Verify setup from a fresh environment
- [ ] Delete `legacy/` and unnecessary artifacts
- [ ] Commit and push

## 9. Definition of Done

1. TXT documents load from `knowledge_base/`.
2. Documents are chunked with source metadata preserved.
3. Embeddings are generated locally.
4. FAISS index and chunk metadata are persisted.
5. The persisted index loads after restarting the application.
6. Users can ask questions through the CLI.
7. Relevant chunks are retrieved semantically.
8. Ollama generates answers using the retrieved context.
9. Answers include meaningful source references.
10. Insufficient context is handled appropriately.
11. Tests pass.
12. Another developer can set up and run the project by following the README.

## 10. Development Principles

- Understand existing code before changing it.
- Refactor instead of rewriting without reason.
- Each component has one clear responsibility.
- Prefer simple Python over unnecessary abstractions.
- Stay within the agreed scope.
- Write tests for meaningful behavior.
- Never silently discard source metadata.
- Keep generated artifacts separate from original documents.
- Commit after completing meaningful milestones.
- Prioritize correctness, readability and maintainability over feature count.
