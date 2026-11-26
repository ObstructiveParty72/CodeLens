"""Run labeled retrieval benchmark: python -m evaluation.run_benchmark --collection NAME --dataset FILE"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from retrieval.retriever import CodeRetriever
from evaluation.metrics import evaluate_retrieval


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--collection', required=True)
    parser.add_argument('--dataset', required=True, type=Path)
    parser.add_argument('--k', type=int, default=5)
    args = parser.parse_args()
    cases = [json.loads(line) for line in args.dataset.read_text(encoding='utf-8').splitlines() if line.strip()]
    retriever = CodeRetriever(collection_name=args.collection)
    print(json.dumps(evaluate_retrieval(retriever, cases, args.k), indent=2))

if __name__ == '__main__':
    main()
