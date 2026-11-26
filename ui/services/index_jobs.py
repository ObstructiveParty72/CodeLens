"""SQLite-backed indexing queue with in-process workers.

Queued jobs survive application restarts and are picked up when the service
starts again. A job interrupted while actively indexing is marked interrupted;
its partially completed vector upserts are safe to retry by re-submitting it.
This is a single-instance queue, not a distributed worker system.
"""
from __future__ import annotations
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from threading import Event, RLock, Thread
from uuid import uuid4
import json
import os
import sqlite3

from ingestion.indexer import RepositoryIndexer

_executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="codelens-index")
_lock = RLock()
_wakeup = Event()
_DB_PATH = Path(os.getenv("CODELENS_JOB_DB", "data/index_jobs.sqlite3")).expanduser()
_DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def _now():
    return datetime.now(timezone.utc).isoformat()


@contextmanager
def _connect():
    conn = sqlite3.connect(_DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _initialize():
    with _connect() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS index_jobs (
            job_id TEXT PRIMARY KEY, repository TEXT NOT NULL, collection TEXT NOT NULL,
            recreate INTEGER NOT NULL DEFAULT 0, status TEXT NOT NULL,
            created_at TEXT NOT NULL, started_at TEXT, finished_at TEXT,
            result_json TEXT, error TEXT
        )""")
        columns = {row[1] for row in conn.execute("PRAGMA table_info(index_jobs)")}
        if "recreate" not in columns:
            conn.execute("ALTER TABLE index_jobs ADD COLUMN recreate INTEGER NOT NULL DEFAULT 0")
        # A running task cannot be resumed safely after process termination.
        conn.execute("""UPDATE index_jobs SET status='interrupted', finished_at=?,
            error='Application restarted while this job was running; submit it again to retry'
            WHERE status='running'""", (_now(),))


def _update(job_id, **fields):
    allowed = {"status", "started_at", "finished_at", "result_json", "error"}
    fields = {k: v for k, v in fields.items() if k in allowed}
    if not fields:
        return
    assignments = ", ".join(f"{key}=?" for key in fields)
    values = [json.dumps(value) if key == "result_json" and value is not None else value
              for key, value in fields.items()]
    with _lock, _connect() as conn:
        conn.execute(f"UPDATE index_jobs SET {assignments} WHERE job_id=?", (*values, job_id))


def _claim(job_id):
    with _lock, _connect() as conn:
        cursor = conn.execute("UPDATE index_jobs SET status='running', started_at=?, error=NULL WHERE job_id=? AND status='queued'",
                              (_now(), job_id))
        return cursor.rowcount == 1


def _run(job_id, repository, collection, recreate):
    if not _claim(job_id):
        return
    try:
        # The worker creates its own configured Qdrant client. This avoids
        # passing Streamlit-cached clients across threads or process boundaries.
        result = RepositoryIndexer(collection_name=collection).index_repository(
            repository, recreate_collection=recreate
        )
        _update(job_id, status="completed", finished_at=_now(), result_json=result)
    except Exception as exc:
        _update(job_id, status="failed", finished_at=_now(), error=f"{type(exc).__name__}: {exc}")


def _dispatch_loop():
    while True:
        try:
            with _connect() as conn:
                rows = conn.execute("SELECT job_id, repository, collection, recreate FROM index_jobs WHERE status='queued' ORDER BY created_at ASC LIMIT 20").fetchall()
            for row in rows:
                _executor.submit(_run, row["job_id"], row["repository"], row["collection"], bool(row["recreate"]))
        except Exception:
            # A transient DB lock is retried on the next wake-up interval.
            pass
        _wakeup.clear()
        _wakeup.wait(timeout=1.0)


_initialize()
_dispatcher = Thread(target=_dispatch_loop, name="codelens-job-dispatcher", daemon=True)
_dispatcher.start()


def submit_index_job(repository: str, collection: str, recreate: bool = False, client=None):
    job_id = uuid4().hex
    with _lock, _connect() as conn:
        conn.execute("INSERT INTO index_jobs(job_id, repository, collection, recreate, status, created_at) VALUES(?,?,?,?,?,?)",
                     (job_id, str(repository), str(collection), int(bool(recreate)), "queued", _now()))
    _wakeup.set()
    return job_id


def _decode(row):
    if row is None:
        return None
    item = dict(row)
    item["result"] = json.loads(item.pop("result_json")) if item.get("result_json") else None
    item["recreate"] = bool(item["recreate"])
    return item


def get_job(job_id: str):
    with _connect() as conn:
        row = conn.execute("SELECT * FROM index_jobs WHERE job_id=?", (job_id,)).fetchone()
    return _decode(row)


def list_jobs(limit=50):
    limit = max(1, min(int(limit), 500))
    with _connect() as conn:
        rows = conn.execute("SELECT * FROM index_jobs ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
    return [_decode(row) for row in rows]
