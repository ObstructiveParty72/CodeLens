"""Qdrant adapter. Storage failures are surfaced; never silently change databases."""
from __future__ import annotations
import hashlib
import os
import uuid
from pathlib import Path
from dotenv import load_dotenv

_SHARED_LOCAL_CLIENT = None


def chunk_point_id(chunk_id: str) -> str:
    """Return a canonical UUID derived deterministically from a chunk identifier."""
    digest = hashlib.sha256(chunk_id.encode("utf-8")).hexdigest()[:32]
    return str(uuid.UUID(hex=digest))


def _qdrant_imports():
    try:
        from qdrant_client import QdrantClient
        from qdrant_client.models import (
            Distance, VectorParams, PointStruct, Filter, FieldCondition,
            MatchValue, PointIdsList,
        )
    except ImportError as exc:
        raise RuntimeError("qdrant-client is required. Install it with `pip install qdrant-client`.") from exc
    return QdrantClient, Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue, PointIdsList


def get_shared_local_client(storage_path="data/qdrant_db"):
    global _SHARED_LOCAL_CLIENT
    if _SHARED_LOCAL_CLIENT is None:
        QdrantClient, *_ = _qdrant_imports()
        Path(storage_path).mkdir(parents=True, exist_ok=True)
        _SHARED_LOCAL_CLIENT = QdrantClient(path=storage_path)
    return _SHARED_LOCAL_CLIENT


class QdrantStore:
    def __init__(self, collection_name="codebase", client=None):
        load_dotenv()
        self.collection_name = collection_name
        self._is_local = False
        if client is not None:
            self.client = client
            self._is_local = None  # caller supplied a client; its topology is unknown here
            return
        QdrantClient, *_ = _qdrant_imports()
        url = os.getenv("QDRANT_URL", "").strip()
        key = os.getenv("QDRANT_API_KEY", "").strip()
        placeholders = ("your-cluster-url" in url.lower() or "your-qdrant-api-key" in key.lower())
        if not url or url.lower() in {"local", ":memory:"} or placeholders:
            self.client = get_shared_local_client()
            self._is_local = True
        else:
            kwargs = {"url": url}
            if key:
                kwargs["api_key"] = key
            self.client = QdrantClient(**kwargs)

    def list_collections(self):
        return [c.name for c in self.client.get_collections().collections]

    def create_collection(self, vector_size: int, recreate: bool = False):
        if vector_size <= 0:
            raise ValueError("vector_size must be positive")
        _, Distance, VectorParams, *_ = _qdrant_imports()
        names = self.list_collections()
        if recreate and self.collection_name in names:
            self.client.delete_collection(self.collection_name)
            names.remove(self.collection_name)
        if self.collection_name not in names:
            self.client.create_collection(self.collection_name, vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE))
            return
        info = self.client.get_collection(self.collection_name)
        vectors = info.config.params.vectors
        existing_size = getattr(vectors, "size", None)
        if existing_size is None and isinstance(vectors, dict):
            if len(vectors) != 1:
                raise ValueError("Existing Qdrant collection uses named/multiple vectors; configure a compatible collection")
            existing_size = next(iter(vectors.values())).size
        if existing_size != vector_size:
            raise ValueError(f"Embedding dimension mismatch: collection has {existing_size}, model produced {vector_size}. Use a new collection or explicitly recreate it.")

    def delete_repository(self, repository_id: str):
        _, _, _, _, Filter, FieldCondition, MatchValue, _ = _qdrant_imports()
        self.client.delete(collection_name=self.collection_name, points_selector=Filter(must=[FieldCondition(key="repository_id", match=MatchValue(value=repository_id))]), wait=True)

    def add_chunks(self, chunks, embeddings, batch_size=100):
        if len(chunks) != len(embeddings):
            raise ValueError(f"Chunk/embedding count mismatch: {len(chunks)} != {len(embeddings)}")
        if batch_size < 1:
            raise ValueError("batch_size must be positive")
        _, _, _, PointStruct, *_ = _qdrant_imports()
        for start in range(0, len(chunks), batch_size):
            points = []
            for chunk, embedding in zip(chunks[start:start + batch_size], embeddings[start:start + batch_size]):
                point_id = chunk_point_id(chunk["chunk_id"])
                vector = embedding.tolist() if hasattr(embedding, "tolist") else list(embedding)
                points.append(PointStruct(id=point_id, vector=vector, payload={"chunk_id": chunk["chunk_id"], "content": chunk["content"], **chunk["metadata"]}))
            self.client.upsert(collection_name=self.collection_name, points=points, wait=True)

    def search(self, query_vector, limit=5):
        vector = query_vector.tolist() if hasattr(query_vector, "tolist") else list(query_vector)
        return self.client.query_points(collection_name=self.collection_name, query=vector, limit=limit, with_payload=True).points

    def repository_points(self, repository_id: str, limit=100000):
        _, _, _, _, Filter, FieldCondition, MatchValue, _ = _qdrant_imports()
        points, offset = [], None
        selector = Filter(must=[FieldCondition(key="repository_id", match=MatchValue(value=repository_id))])
        while len(points) < limit:
            batch, offset = self.client.scroll(collection_name=self.collection_name, scroll_filter=selector, limit=min(256, limit-len(points)), offset=offset, with_payload=True, with_vectors=False)
            points.extend(batch)
            if offset is None:
                break
        return points

    def delete_points(self, point_ids):
        if point_ids:
            *_, PointIdsList = _qdrant_imports()
            self.client.delete(collection_name=self.collection_name, points_selector=PointIdsList(points=point_ids), wait=True)

    def scroll(self, limit=10000):
        points, offset = [], None
        while len(points) < limit:
            batch, offset = self.client.scroll(collection_name=self.collection_name, limit=min(256, limit-len(points)), offset=offset, with_payload=True, with_vectors=False)
            points.extend(batch)
            if offset is None:
                break
        return points
