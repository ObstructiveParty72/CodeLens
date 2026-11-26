# Changelog

## 0.4.0 – Complete workbench and verification pass

### Added / improved
- Extracted Dashboard, Index, Ask, History, Settings and About into independent page modules while preserving their existing Streamlit workflows and navigation.
- Moved local authentication and history persistence into dedicated UI services.
- Added a SQLite-backed indexing queue. Queued work survives restarts; jobs interrupted during active execution are explicitly marked for retry.
- Added a configurable optional CrossEncoder reranker after hybrid dense/BM25 retrieval and reciprocal-rank fusion.
- Added retrieval evaluation utilities for Recall@K, Precision@K, MRR and nDCG@K, plus a JSONL benchmark runner.
- Made Sentence Transformers, Tree-sitter, GitPython and Qdrant imports lazy so offline tests and lightweight modules can be imported without initializing large models or external clients.
- Removed unnecessary embedding-model loading at Streamlit startup.
- Added repository scan limits, safer GitHub URL validation, improved ignored-directory filtering and more complete symbol parent tracking.
- Made the FastAPI protected endpoints fail closed when `CODELENS_API_KEY` is not configured.
- Added FastAPI endpoint tests, ingestion-to-chunk tests, offline RAG tests, indexer stale-point reconciliation tests, Qdrant adapter tests, and UI-service tests.
- Moved network/model demonstration scripts into `examples/` so `pytest` never executes them during collection.
- Updated documentation, environment examples and package metadata.

### Verification
- `python -m compileall -q .` passes.
- `pytest -q` passes all 43 offline tests.
- Coverage run: 74% across the selected backend, ingestion, retrieval, vector-store, UI-service and evaluation modules.
- FastAPI routes were exercised with `TestClient` and external services mocked.
- Retrieval and ingestion flows were exercised end-to-end with deterministic offline fakes/local fixtures.

### Remaining limitations
- A real Streamlit browser session was not launched in the build environment because Streamlit is not installed there and package installation was unavailable. UI modules compile and core page code is modularized, but visual/manual browser QA remains.
- Real Qdrant Cloud/local server, Groq generation, and SentenceTransformer model inference were not run in this environment. Those require the project dependencies, model download and user credentials.
- The SQLite worker queue is single-instance, not distributed. Running jobs interrupted during shutdown are marked `interrupted`; resubmit them to retry.
- Hybrid lexical search scans up to 10,000 points per query. Larger deployments should use a dedicated sparse index or server-side hybrid retrieval.
- Tree-sitter structural extraction currently covers Python, JavaScript and TypeScript. Other supported extensions use text chunking.
- Dependency graph extraction is static and heuristic; dynamic imports and runtime relationships may be missed.
- AI Code Review is advisory, file-scoped and does not execute code or prove vulnerabilities.
- Streamlit remains a local single-profile application. Its history is not tenant-isolated and is not ready for multi-user hosting.
- Existing pre-0.4.0 Qdrant points may lack repository identity metadata. Rebuild into a fresh collection or explicitly recreate the old collection once to migrate cleanly.

## 0.3.0 – Reliability and retrieval pass

- Added hybrid dense and BM25-style lexical retrieval with reciprocal-rank fusion.
- Added bounded, deduplicated context construction.
- Added repository-scoped stable chunk identities and stale-point reconciliation.
- Added Qdrant dimension checks and chunk/embedding count validation.
- Removed silent storage fallback behavior.
- Added Tree-sitter extraction for Python, JavaScript and TypeScript.
- Added API request validation, path allowlisting and safer source analysis responses.
- Added local PBKDF2-HMAC-SHA256 password hashing and migration away from plaintext local profiles.

## Advanced workbench pass

- Added Code Explorer, Architecture Visualizer, AI Code Review and Background Jobs pages.
- Added static dependency graph extraction and background indexing API endpoints.
- Extracted the UI theme stylesheet and added initial UI service modules.


## 0.4.1 — Groq-only Rose Atelier refresh

- Removed the former Google LLM provider, SDK dependency, and related configuration.
- Configured Groq as the sole LLM provider.
- Set `openai/gpt-oss-20b` as the default because Groq shut down `llama-3.1-8b-instant` for standard developer/free access on 2026-08-16.
- Reworked the Streamlit theme into a restrained rose-gold editorial workbench with a dotted canvas, warm dark navigation rail, asymmetric card styling, and rose-gold controls.

## 0.5.0 — Repository workflows

- Added bounded repository-wide Groq code review with per-file reports and severity aggregation.
- Added click-through navigation between architecture dependencies and source files.
- Added Python AST symbol navigation, multi-language declaration discovery, and repository-wide exact/regex search in Code Explorer.
- Simplified the dashboard around core metrics and primary workflows.
- Added inline citation auditing against retrieved file/line ranges and expanded RAG grounding instructions.
- Added tests for citation validation, symbol extraction, and repository review batching.
