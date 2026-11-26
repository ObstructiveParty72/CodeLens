"""JSON-backed local history persistence for the single-user Streamlit app."""
from __future__ import annotations
import json
from datetime import datetime
from pathlib import Path


def load_history(path):
    target = Path(path)
    if target.exists():
        try:
            value = json.loads(target.read_text(encoding="utf-8"))
            if isinstance(value, dict):
                return {"projects": value.get("projects", []), "qa": value.get("qa", [])}
        except (OSError, ValueError, TypeError):
            pass
    return {"projects": [], "qa": []}


def save_history(history, path):
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(history, indent=2), encoding="utf-8")


def add_project(history, repo, collection, files, chunks, path):
    now = datetime.now()
    entry = {"id": now.isoformat(), "repo": repo, "collection": collection,
             "files": files, "chunks": chunks, "date": now.strftime("%b %d, %Y %H:%M"),
             "ts": now.timestamp()}
    history["projects"] = [p for p in history.get("projects", []) if p.get("collection") != collection]
    history["projects"].insert(0, entry)
    history["projects"] = history["projects"][:30]
    save_history(history, path)


def add_qa(history, collection, question, answer, path):
    now = datetime.now()
    history.setdefault("qa", []).insert(0, {"id": now.isoformat(), "collection": collection,
        "question": question, "answer": answer, "date": now.strftime("%b %d %H:%M"),
        "ts": now.timestamp()})
    history["qa"] = history["qa"][:200]
    save_history(history, path)
