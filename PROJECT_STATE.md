# Basic-Local-RAG: Project State

Last updated: 2026-12-20

## Current status

**Milestone 0 complete.** Next up: Milestone 1 (loader and chunker). Not started.

## Completed

### Milestone 0: Environment and project preparation
- [x] Inspected the legacy code (7 files) and reviewed `REFACTOR.md`
- [x] Created refactoring branch `refactor/basic-local-rag`
- [x] Created virtual environment `.venv` and `requirements.txt`
- [x] Installed Ollama and pulled `qwen2.5:3b`
- [x] Verified generation from the terminal and from the Python `ollama` package
- [x] Checked resource use with `ollama ps`
- [x] Created folder skeleton, `src/config.py`, `pytest.ini`, `.gitignore`
- [x] Verified pytest runs, config paths resolve, and `faiss`, `sentence_transformers` and `ollama` import

## Pending

- [ ] Milestone 1: `loader.py` and `chunker.py` with tests
- [ ] Milestone 2: `embedder.py`, `vector_store.py`, `indexer.py` and `main.py index`
- [ ] Milestone 3: `retriever.py` and `context_builder.py`
- [ ] Milestone 4: `generator.py` (Ollama, mocked tests)
- [ ] Milestone 5: `rag_pipeline.py` and `main.py ask`
- [ ] Milestone 6: full tests, README, cleanup (delete `legacy/`), final push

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

## Known issues in legacy code (to fix during refactor)

- [ ] Query flow broken: `rag_pipeline.py` passes a raw string to `retrieve()`, which expects an embedding
- [ ] 500-word chunks exceed the ~256-token limit of `all-MiniLM-L6-v2`, so text is silently truncated (use 200 words)
- [ ] Chunk size inconsistent: every chunk after the first is `chunk_size + overlap` words
- [ ] Chunks carry no metadata or IDs; source information is lost
- [ ] Import-time side effects in `embed.py` (model load) and `retrieve.py` (file load and prints)
- [ ] Inconsistent import paths (`src.retrieve`, `chatbot.llm`, `.utils`, top-level `config`)
- [ ] Pickle used for chunk storage (replace with `chunks.json`)
- [ ] Hardcoded `retrieved_docs[:3]` ignores `top_k`
- [ ] `llm.py` turns exceptions into fake assistant answers
- [ ] No handling for empty retrieval or insufficient context
- [ ] `utils.py` is obsolete (`clean_response` targets `</think>` tags that `qwen2.5:3b` does not emit)

## Notes

- `src/generator.py` currently holds a throwaway Ollama test. It will be rewritten in Milestone 4, so do not build on it.
- `legacy/` holds the old code for reference only. It is git-ignored and will be deleted in Milestone 6.
- The duplicated query orchestration mentioned in the original `REFACTOR.md` could not be verified, because `query.py` and `index.py` were not provided.
