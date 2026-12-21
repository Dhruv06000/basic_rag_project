from src.config import CHUNK_SIZE, CHUNK_OVERLAP


def chunk_documents(
    documents: list[dict],
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
) -> list[dict]:
    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than 0")
    if overlap < 0:
        raise ValueError("Overlap cannot be negative")
    if overlap >= chunk_size:
        raise ValueError("Overlap must be less than chunk size")

    step = chunk_size - overlap

    chunks = []
    chunk_counter = 1  # runs across ALL documents, not reset per document

    for doc in documents:
        words = doc["content"].split()

        for start in range(0, len(words), step):
            end = start + chunk_size

            chunks.append({
                "chunk_id": f"chunk_{chunk_counter:03d}",
                "text": " ".join(words[start:end]),
                "metadata": doc["metadata"].copy(),
            })
            chunk_counter += 1

            if end >= len(words):
                break  # this chunk reached the end of the document

    return chunks