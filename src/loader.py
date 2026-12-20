from pathlib import Path
from src.config import KNOWLEDGE_BASE_DIR

def load_documents(folder_path: str | Path = KNOWLEDGE_BASE_DIR) -> list[dict]:
    
  folder = Path(folder_path)
  # 1. If the folder doesn't exist -> raise FileNotFoundError (clear message)
  if not folder.is_dir():
    raise FileNotFoundError(f"The folder '{folder_path}' is not an existing folder.")

  documents: list[dict] = []
  # 2. Loop over sorted(folder.glob("*.txt"))
  for file_path in sorted(folder.glob("*.txt")):
    try:
      content = file_path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
      print(f"Warning: Could not read file '{file_path}'")
      continue
    if not content.strip():
      print(f"Warning: File '{file_path}' is empty or contains only whitespace. Skipping.")
      continue
    documents.append({"content": content, "metadata": {"source": file_path.name}})
  if not documents:
    raise ValueError(f"No valid text files found in the folder '{folder_path}'.")
  return documents
