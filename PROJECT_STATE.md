# Basic-Local-RAG: Project State

Last updated: 2026-12-22

## Current status

**Milestones 0 and 1 complete.** Next up: Milestone 2 (embedder, vector store, indexer). Not started.

## Completed

### Milestone 0: Environment and project preparation
- [x] Inspected the legacy code and reviewed `REFACTOR.md`
- [x] Created branch `refactor/basic-local-rag`, virtual environment and `requirements.txt`
- [x] Installed Ollama, pulled `qwen2.5:3b`, verified generation from terminal and Python
- [x] Created folder skeleton, `src/config.py`, `pytest.ini`, `.gitignore`
- [x] Moved documents to `knowledge_base/` (21 ML documents)

### Milestone 1: Loader and chunker
- [x] `src/loader.py`: sorted TXT loading, `metadata["source"]` is the filename, skips empty/unreadable files, raises on missing folder or no usable documents
- [x] `src/chunker.py`: exactly `chunk_size` words per chunk, correct overlap via `step = chunk_size - overlap`, no tiny trailing chunk, stable IDs across documents, metadata copied per chunk, parameter validation
- [x] 19 tests passing (7 loader, 12 chunker)
- [x] Real data check: 21 documents produce 24 chunks (chunk size 200, overlap 40)

## Pending

- [ ] Milestone 2: `embedder.py`, `vector_store.py`, `indexer.py` and `main.py index`
- [ ] Milestone 3: `retriever.py` and `context_builder.py`
- [ ] Milestone 4: `generator.py` (Ollama, mocked tests)
- [ ] Milestone 5: `rag_pipeline.py` and `main.py ask`
- [ ] Milestone 6: full tests, README, cleanup (delete `legacy/`, `index.py`, `query.py`), final push

## Environment notes

| Item | Value |
|---|---|
| OS | Windows (PowerShell) |
| Python | 3.11.2 |
| Ollama | 0.40.25 |
| Model | `qwen2.5:3b`, about 2.2 GB |
| Processor (`ollama ps`) | 100% GPU |
| Context window | 4096 |
| Run modules with | `python -m src.<module>` (not `python src.<module>`) |

## Known issues in legacy code

Fixed:
- [x] Chunk size exceeded the embedding model's ~256-token limit (now 200 words)
- [x] Inconsistent chunk sizes (overlap math)
- [x] No chunk metadata or IDs
- [x] Pickle replaced by JSON plan (artifact format decided; implemented in Milestone 2)

Still to fix:
- [ ] Query flow broken: raw string passed to `retrieve()`, which expects an embedding
- [ ] Import-time side effects in embedding and retrieval modules
- [ ] Inconsistent import paths
- [ ] Hardcoded `retrieved_docs[:3]` ignores `top_k`
- [ ] LLM errors turned into fake assistant answers
- [ ] No handling for empty retrieval or insufficient context

## Notes

- `src/generator.py` holds a throwaway Ollama test. It will be rewritten in Milestone 4.
- `legacy/` holds the old code for reference only and is git-ignored.
- `index.py` and `query.py` in the repo root are stale. `main.py` replaces them: delete `index.py` after Milestone 2 and `query.py` after Milestone 5.
- Decision: plain dicts (not Pydantic) for documents and chunks, so they serialize directly to `chunks.json`.
- Many documents are under 200 words and become one chunk each, which is expected.
