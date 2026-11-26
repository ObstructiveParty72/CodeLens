"""Offline retrieval metrics for labeled repository question sets."""
from __future__ import annotations


def evaluate_retrieval(retriever, cases, k=5):
    if k < 1:
        raise ValueError("k must be positive")
    totals = {"recall_at_k": 0.0, "precision_at_k": 0.0, "mrr": 0.0, "ndcg_at_k": 0.0}
    count = 0
    for case in cases:
        expected = set(case.get("relevant_files") or [])
        if not expected:
            continue
        results = retriever.retrieve(case["question"], top_k=k)
        ranked = [((r.payload or {}).get("file_path"), (r.payload or {}).get("name")) for r in results]
        relevant = [i for i, (path, name) in enumerate(ranked, 1) if path in expected or f"{path}::{name}" in expected]
        matched_files = {path for path, name in ranked if path in expected or f"{path}::{name}" in expected}
        hits = len(matched_files)
        totals["recall_at_k"] += hits / len(expected)
        totals["precision_at_k"] += hits / k
        totals["mrr"] += 1 / relevant[0] if relevant else 0.0
        # Count each relevant source file once even if multiple chunks were returned.
        unique_relevant_ranks = []
        seen = set()
        for rank, (path, name) in enumerate(ranked, 1):
            key = path if path in expected else f"{path}::{name}"
            if (path in expected or key in expected) and key not in seen:
                seen.add(key)
                unique_relevant_ranks.append(rank)
        dcg = sum(1 / __import__("math").log2(rank + 1) for rank in unique_relevant_ranks)
        ideal = sum(1 / __import__("math").log2(rank + 1) for rank in range(1, min(len(expected), k) + 1))
        totals["ndcg_at_k"] += dcg / ideal if ideal else 0.0
        count += 1
    if not count:
        return {**{key: 0.0 for key in totals}, "queries": 0}
    return {**{key: round(value / count, 4) for key, value in totals.items()}, "queries": count}
