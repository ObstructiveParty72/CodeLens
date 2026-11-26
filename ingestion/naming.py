import re

def sanitize_collection_name(name: str) -> str:
    """Normalize user-provided names to Qdrant-compatible collection names."""
    clean = re.sub(r"[^a-zA-Z0-9_-]", "_", name).strip("_").lower()
    return clean or "codebase"
