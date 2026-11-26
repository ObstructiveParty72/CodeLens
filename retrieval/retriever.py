"""Hybrid dense + BM25-style lexical retrieval with reciprocal-rank fusion."""
from __future__ import annotations
import math
import os
import re
from collections import Counter
from types import SimpleNamespace
from embeddings.embedder import CodeEmbedder
from vector_store.qdrant_store import QdrantStore
from ingestion.naming import sanitize_collection_name

# Include one-character identifiers: they occur frequently in source code.
TOKEN_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*|\d+")

def _tokens(text: str):
    return [token.lower() for token in TOKEN_RE.findall(text or "")]

class CodeRetriever:
    def __init__(self, collection_name="codebase", client=None, rrf_k=60,
                 embedder=None, vector_store=None, lexical_scan_limit=10000, reranker=None):
        self.embedder = embedder or CodeEmbedder()
        self.vector_store = vector_store or QdrantStore(
            collection_name=sanitize_collection_name(collection_name), client=client
        )
        self.rrf_k = rrf_k
        self.lexical_scan_limit = max(1, int(lexical_scan_limit))
        self.reranker = reranker
        self.rerank_candidates = max(1, int(os.getenv("CODELENS_RERANK_CANDIDATES", "20")))
        reranker_model = os.getenv("CODELENS_RERANKER_MODEL", "").strip()
        if self.reranker is None and reranker_model:
            try:
                from sentence_transformers import CrossEncoder
            except ImportError as exc:
                raise RuntimeError("A configured CODELENS_RERANKER_MODEL requires sentence-transformers") from exc
            self.reranker = CrossEncoder(reranker_model)

    def retrieve(self, query, top_k=5):
        if not isinstance(query, str) or not query.strip():
            return []
        if top_k < 1:
            raise ValueError("top_k must be positive")
        vectors = self.embedder.embed([query])
        if not vectors:
            return []
        dense = self.vector_store.search(vectors[0], limit=max(top_k * 4, 20))
        corpus = self.vector_store.scroll(limit=self.lexical_scan_limit)
        q_terms = set(_tokens(query))
        tokenized, document_frequency = [], Counter()
        for point in corpus:
            payload = point.payload or {}
            searchable = " ".join(str(payload.get(k, "")) for k in ("name", "parent", "file_path", "content", "type"))
            terms = _tokens(searchable)
            if not terms:
                continue
            unique_terms = set(terms)
            tokenized.append((point, terms, searchable.lower()))
            document_frequency.update(q_terms.intersection(unique_terms))
        avg_length = sum(len(terms) for _, terms, _ in tokenized) / max(len(tokenized), 1)
        total_docs = len(tokenized)
        k1, b = 1.5, 0.75
        lexical = []
        for point, terms, lowered in tokenized:
            frequencies = Counter(terms)
            score = 0.0
            for term in q_terms:
                frequency = frequencies.get(term, 0)
                if not frequency:
                    continue
                df = document_frequency[term]
                idf = math.log(1 + (total_docs - df + 0.5) / (df + 0.5))
                denominator = frequency + k1 * (1 - b + b * len(terms) / max(avg_length, 1))
                score += idf * frequency * (k1 + 1) / denominator
                if len(term) > 2 and term in lowered:
                    score += 1.0
            if score > 0:
                lexical.append((score, point))
        lexical.sort(key=lambda item: item[0], reverse=True)
        ranks, by_id = {}, {}
        for rank, point in enumerate(dense, 1):
            key = str(point.id)
            ranks[key] = ranks.get(key, 0.0) + 1 / (self.rrf_k + rank)
            by_id[key] = point
        for rank, (_, point) in enumerate(lexical[:max(top_k * 4, 20)], 1):
            key = str(point.id)
            payload = point.payload or {}
            identifiers = set(_tokens(f"{payload.get('name', '')} {payload.get('parent', '')}"))
            exact_identifier_bonus = 0.02 if q_terms.intersection(identifiers) else 0.0
            ranks[key] = ranks.get(key, 0.0) + 1 / (self.rrf_k + rank) + exact_identifier_bonus
            by_id[key] = point
        ordered = sorted(ranks, key=ranks.get, reverse=True)[:max(top_k, self.rerank_candidates)]
        candidates = [SimpleNamespace(id=key, payload=by_id[key].payload, score=ranks[key]) for key in ordered]
        if self.reranker and candidates:
            pairs = []
            for item in candidates:
                payload = item.payload or {}
                document = "\n".join(str(payload.get(field, "")) for field in ("name", "parent", "file_path", "content"))
                pairs.append((query, document))
            scores = self.reranker.predict(pairs)
            if len(scores) != len(candidates):
                raise RuntimeError("Reranker returned a different number of scores than candidate documents")
            candidates = [SimpleNamespace(id=item.id, payload=item.payload, score=float(score))
                          for item, score in zip(candidates, scores)]
            candidates.sort(key=lambda item: item.score, reverse=True)
        return candidates[:top_k]
