"""CodeLens API. Configure CODELENS_API_KEY before exposing it beyond localhost."""
import hmac
import os
from pathlib import Path
from urllib.parse import urlparse
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Header, Depends
from pydantic import BaseModel, Field, field_validator

from ingestion.pipeline import IngestionPipeline
from ingestion.indexer import RepositoryIndexer, sanitize_collection_name
from retrieval.rag_pipeline import RAGPipeline
from vector_store.qdrant_store import QdrantStore
from ui.services.index_jobs import submit_index_job, get_job

load_dotenv()
app = FastAPI(title="CodeLens API", description="AI codebase intelligence API", version="0.4.0")


def require_api_key(x_api_key: str | None = Header(default=None)):
    expected = os.getenv("CODELENS_API_KEY", "").strip()
    if not expected:
        raise HTTPException(status_code=503, detail="API access is disabled until CODELENS_API_KEY is configured")
    if not x_api_key or not hmac.compare_digest(x_api_key, expected):
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


def validate_repository_target(target: str):
    parsed = urlparse(target)
    if parsed.scheme or parsed.netloc:
        try:
            port = parsed.port
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid repository URL port")
        parts = [part for part in parsed.path.split("/") if part]
        if (parsed.scheme != "https" or parsed.hostname not in {"github.com", "www.github.com"}
                or parsed.username or parsed.password or port not in (None, 443)
                or parsed.query or parsed.fragment or len(parts) != 2):
            raise HTTPException(status_code=400, detail="Only standard HTTPS GitHub owner/repository URLs are accepted")
        return target
    path = Path(target).expanduser().resolve()
    roots = [Path(p).expanduser().resolve() for p in os.getenv("CODELENS_ALLOWED_ROOTS", str(Path.cwd())).split(os.pathsep) if p]
    if not any(path == root or root in path.parents for root in roots):
        raise HTTPException(status_code=403, detail="Local repository path is outside CODELENS_ALLOWED_ROOTS")
    if not path.is_dir():
        raise HTTPException(status_code=404, detail="Repository directory does not exist")
    return str(path)

class RepositoryAnalyzeRequest(BaseModel):
    repo_url_or_path: str = Field(..., min_length=1, max_length=2048)

    @field_validator("repo_url_or_path")
    @classmethod
    def no_control_chars(cls, value):
        if any(ord(ch) < 32 for ch in value): raise ValueError("Control characters are not allowed")
        return value

class RepositoryIndexRequest(RepositoryAnalyzeRequest):
    collection_name: str | None = Field(default=None, max_length=128)
    recreate: bool = False

class QueryRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=8000)
    collection_name: str = Field(default="codebase", min_length=1, max_length=128)
    top_k: int = Field(default=5, ge=1, le=20)
    provider: str | None = Field(default=None)
    model: str | None = Field(default=None, max_length=128)

@app.get("/")
def root():
    return {"message": "Welcome to CodeLens API", "version": app.version}

@app.get("/health")
def health_check():
    status = {"api": "ok", "qdrant": "unknown"}
    try:
        QdrantStore().list_collections()
        status["qdrant"] = "ok"
    except Exception:
        status["qdrant"] = "unavailable"
    return {"status": "ok" if status["qdrant"] == "ok" else "degraded", "dependencies": status}

@app.get("/collections", dependencies=[Depends(require_api_key)])
def list_collections():
    try: return {"collections": QdrantStore().list_collections()}
    except Exception: raise HTTPException(status_code=503, detail="Vector database is unavailable")

@app.post("/repository/analyze", dependencies=[Depends(require_api_key)])
def analyze_repository(request: RepositoryAnalyzeRequest):
    try:
        target = validate_repository_target(request.repo_url_or_path)
        result = IngestionPipeline().ingest(target)
        return {"repository_path": result["repository_path"], "total_files": len(result["files"]), "total_chunks": len(result["chunks"]), "parse_errors": sum(bool(f.get("parse_error")) for f in result["files"]), "files": [{"path": f["path"], "language": f["language"], "size": f["size"], "parse_error": f.get("parse_error")} for f in result["files"]]}
    except HTTPException: raise
    except FileNotFoundError: raise HTTPException(status_code=404, detail="Repository not found")
    except Exception: raise HTTPException(status_code=500, detail="Repository analysis failed; inspect server logs")

@app.post("/repository/index", dependencies=[Depends(require_api_key)])
def index_repository(request: RepositoryIndexRequest):
    try:
        target = validate_repository_target(request.repo_url_or_path)
        name = request.collection_name or f"{Path(target.rstrip('/')).stem}_codebase"
        collection = sanitize_collection_name(name)
        result = RepositoryIndexer(collection_name=collection).index_repository(target, recreate_collection=request.recreate)
        return {"status": "success", "collection_name": collection, **result}
    except HTTPException: raise
    except Exception: raise HTTPException(status_code=500, detail="Repository indexing failed; inspect server logs")

@app.post("/query", dependencies=[Depends(require_api_key)])
def query_codebase(request: QueryRequest):
    try:
        rag = RAGPipeline(collection_name=sanitize_collection_name(request.collection_name), model=request.model, provider=request.provider)
        return rag.answer(question=request.question, top_k=request.top_k)
    except Exception: raise HTTPException(status_code=503, detail="Query failed; check vector database and LLM configuration")


@app.post("/jobs/index", dependencies=[Depends(require_api_key)])
def create_index_job(request: RepositoryIndexRequest):
    target = validate_repository_target(request.repo_url_or_path)
    name = request.collection_name or f"{Path(target.rstrip('/')).stem}_codebase"
    collection = sanitize_collection_name(name)
    job_id = submit_index_job(target, collection, request.recreate)
    return {"job_id": job_id, "status": "queued", "collection_name": collection}


@app.get("/jobs/{job_id}", dependencies=[Depends(require_api_key)])
def read_index_job(job_id: str):
    job = get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Indexing job not found")
    return job
