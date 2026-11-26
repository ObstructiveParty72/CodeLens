"""SentenceTransformer wrapper with lazy optional dependency loading."""
from __future__ import annotations
import functools

@functools.lru_cache(maxsize=2)
def _load_model(model_name: str):
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError as exc:
        raise RuntimeError(
            "Sentence Transformers is required for embedding generation. "
            "Install project dependencies with `pip install -r requirements.txt`."
        ) from exc
    return SentenceTransformer(model_name)

class CodeEmbedder:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2", model=None):
        self.model_name = model_name
        self.model = model if model is not None else _load_model(model_name)

    def embed(self, texts, batch_size=32):
        if not texts:
            return []
        if batch_size < 1:
            raise ValueError("batch_size must be positive")
        return self.model.encode(
            texts, normalize_embeddings=True, batch_size=batch_size,
            show_progress_bar=len(texts) > 100,
        )
