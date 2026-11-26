# CodeLens 0.4.1 – Test and verification report

## Automated checks completed

| Check | Result |
|---|---:|
| Python bytecode compilation (`python -m compileall -q .`) | Passed |
| Pytest suite (`pytest -q`) | **57 passed** |
| Pytest collection | 57 tests collected; no external demo scripts executed |
| FastAPI `TestClient` route checks | Passed with external services mocked |
| Local repository scan → chunk creation | Passed using a temporary fixture repository |
| RAG retrieval → context → answer → source references | Passed with deterministic offline fakes |
| Indexer upsert → stale-point cleanup | Passed with a fake vector store |
| Qdrant adapter validation and payload construction | Passed with a fake Qdrant client/model layer |
| Core UI module syntax and routing checks | Passed |
| Groq client default model, API-key handling, retirement guard and Enterprise override | Passed |
| Rose-gold theme tokens and dotted background checks | Passed |
| Retrieval benchmark CLI help | Passed |

## Environment constraints

The build environment did not have Streamlit, Qdrant Client, Sentence Transformers, Tree-sitter, GitPython, or the Groq SDK installed. An attempt to install dependencies failed because package-index DNS/network access was unavailable.

Therefore, the following live checks could not be performed here:

- Launching Streamlit and manually testing the UI in a browser.
- Connecting to a real local or cloud Qdrant instance.
- Downloading/loading `all-MiniLM-L6-v2` or an optional CrossEncoder model.
- Cloning a real GitHub repository through GitPython.
- Generating a real Groq response.
- Running a full production deployment with both Streamlit and FastAPI.

Tests for those integration boundaries use offline fakes where possible. They verify application behavior and request/response contracts, but do not prove that external credentials, model downloads, provider APIs or a specific Qdrant server configuration work.

## Remaining work before production use

1. Install dependencies on the target CachyOS machine and run `pytest -q` there.
2. Launch Streamlit, test all navigation and workflows, and verify the visual layout at desktop and mobile widths.
3. Configure Qdrant and a Groq API key; perform a real repository index, query, update, deletion and re-index cycle.
4. Build a labeled benchmark from real repositories and compare retrieval metrics before/after optional reranking.
5. Add per-user authentication and tenant-isolated storage before hosting the Streamlit app for multiple users.
6. Use a distributed worker/queue (Redis + RQ/Celery) if deploying more than one application instance.
7. Consider a native sparse-vector/BM25 index when repositories exceed the current 10,000-point lexical scan limit.
8. Expand Tree-sitter grammars and dependency graph handling for additional languages, dynamic imports and alias resolution.

No live production-service or browser test is claimed as passed in this report.


## 0.4.1 provider and UI refresh

- LLM generation is now Groq-only. The Google provider and SDK dependency have been removed.
- The default model is `openai/gpt-oss-20b`; the retired Llama 3.1 8B Instant model is available as an explicit override only for eligible Enterprise accounts.
- The Streamlit theme now uses a warm rose-gold palette, a subtle dotted canvas, a dark plum navigation rail, and intentionally asymmetric editorial cards.
- Re-run this report's offline test suite after installing the project's dependencies. Real Groq requests still require a valid API key and network access.


## 0.5.0 repository workflow improvements

- Repository-wide code review supports up to 160 selected source files, processed in bounded batches of 40 files / 250 KB. Failed files are reported separately; findings are aggregated by severity.
- Architecture dependency selections and incoming/outgoing dependency controls now open the chosen source in Code Explorer.
- Code Explorer includes Python AST symbol navigation, lightweight declaration discovery for common JS/TS/Java/Go/Rust syntax, and exact-text/regex repository search.
- Dashboard is simplified around repository status, core metrics, and the five primary workflows.
- RAG answers request exact inline path/line citations; a citation audit flags missing, unmatched, and out-of-range citations against retrieved chunks.
- Offline test suite: 57 tests passed after these changes. Streamlit, Qdrant, Groq and browser-level integration checks remain unverified in this build environment.
