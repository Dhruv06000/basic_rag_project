from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Paths
KNOWLEDGE_BASE_DIR = PROJECT_ROOT / "knowledge_base"
PROCESSED_DIR = PROJECT_ROOT / "data"
INDEX_FILE = PROCESSED_DIR / "index.faiss"
CHUNKS_FILE = PROCESSED_DIR / "chunks.json"

# Embeddings
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Chunking (measured in words)
CHUNK_SIZE = 200
CHUNK_OVERLAP = 40

# Retrieval
TOP_K = 4

# Generation
OLLAMA_MODEL = "qwen2.5:3b"
OLLAMA_TEMPERATURE = 0.1