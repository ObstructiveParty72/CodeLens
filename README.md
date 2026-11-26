 HEAD
#  Codebase RAG — AI Software Engineer

An AI-powered **Codebase Question Answering System** that allows developers to ask natural-language questions about an entire software repository.

Instead of manually searching through hundreds of files, developers can ask questions such as:

> **"Where is authentication implemented?"**

> **"How does the rate limiter work?"**

> **"Which files handle database connections?"**

> **"Explain the request flow from the API endpoint to the database."**

The system retrieves the most relevant parts of the codebase and uses an LLM to generate a context-aware answer.

---

##  Why Codebase RAG?

Large software repositories are difficult to understand because important information is distributed across:

* Multiple files
* Classes and functions
* Configuration files
* Dependencies
* Documentation
* Different modules

Traditional keyword search is often insufficient because a developer may not know the exact function or file name they are looking for.

**Codebase RAG combines code ingestion, embeddings, vector search, and LLM-based generation to create an AI assistant that understands a repository.**

---

##  Features

###  Repository Ingestion

Load and analyze a complete local or GitHub repository.

The ingestion pipeline:

```text
Repository
    ↓
File Discovery
    ↓
File Filtering
    ↓
Code Parsing
    ↓
Code Chunking
    ↓
Embedding Generation
    ↓
Vector Store
```

---

###  Code-Aware Processing

Instead of treating source code as ordinary text, the system is designed around code-specific structures such as:

* Files
* Classes
* Functions
* Methods
* Imports
* Modules

This allows retrieval to return meaningful pieces of the codebase.

---

###  Semantic Retrieval

User questions are converted into embeddings and compared against indexed code chunks.

For example:

```text
User Query
    ↓
"What handles authentication?"
    ↓
Query Embedding
    ↓
Vector Similarity Search
    ↓
Relevant Code Chunks
```

This makes it possible to find relevant code even when the user's wording does not exactly match the source code.

---

###  LLM-Powered Answers

Retrieved code is supplied to the language model as context.

The LLM then generates an explanation based on the retrieved repository information.

```text
Question
    ↓
Retriever
    ↓
Relevant Code
    ↓
LLM
    ↓
Context-Aware Answer
```

---

###  Interactive UI

The project includes a Streamlit-based interface where developers can interact with the Codebase RAG system.

---

##  System Architecture

```text
                    ┌─────────────────────┐
                    │    GitHub / Local   │
                    │     Repository      │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ Repository Ingestion│
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │   File Filtering    │
                    │   & Code Parsing    │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │    Code Chunking     │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ Embedding Generation│
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │    Vector Store     │
                    │      Qdrant         │
                    └──────────┬──────────┘
                               │
                     User Question
                               │
                               ▼
                    ┌─────────────────────┐
                    │  Query Embedding    │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │  Semantic Retrieval │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │        LLM          │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ Answer + References │
                    └─────────────────────┘
```

---

##  Project Structure

```text
CodeBase_RAG/
│
├── backend/
│   └── API/backend services
│
├── embeddings/
│   └── Embedding generation
│
├── ingestion/
│   ├── Repository loading
│   ├── File scanning
│   ├── File filtering
│   └── Code processing
│
├── llm/
│   └── LLM interaction and generation
│
├── retrieval/
│   └── Semantic retrieval logic
│
├── vector_store/
│   └── Vector database operations
│
├── ui/
│   └── Streamlit interface
│
├── tests/
│   └── Test cases
│
├── requirements.txt
├── pyproject.toml
├── .gitignore
└── README.md
```

---

##  Tech Stack

| Technology      | Purpose                        |
| --------------- | ------------------------------ |
| **Python**      | Core programming language      |
| **FastAPI**     | Backend/API layer              |
| **Streamlit**   | Interactive frontend           |
| **Qdrant**      | Vector database                |
| **Tree-sitter** | Code parsing                   |
| **BM25 + Qdrant** | Hybrid lexical and dense retrieval |
| **Groq API** | LLM answer generation (Groq-only) |
| **RAG**         | Retrieval-Augmented Generation |

The repository currently defines Python `>=3.11` in `pyproject.toml`.

---

##  Example Questions

Once a repository has been indexed, you can ask questions such as:

### Architecture

```text
How is this project structured?
```

### Authentication

```text
Where is authentication implemented?
```

### Database

```text
How does the application connect to the database?
```

### API Flow

```text
Explain what happens when a request reaches the API.
```

### Specific Function

```text
What does the RepositoryScanner class do?
```

### Dependencies

```text
Which modules depend on the retrieval system?
```

### Debugging

```text
Where could this error originate from?
```

---

##  RAG Pipeline

The application follows a Retrieval-Augmented Generation workflow.

### Step 1 — Repository Ingestion

The repository is scanned recursively to identify relevant source files.

Unnecessary files such as generated files, caches, and other ignored content can be excluded.

### Step 2 — Code Processing

Source files are processed and divided into meaningful chunks.

### Step 3 — Embedding Generation

Each chunk is converted into a numerical vector representation.

### Step 4 — Vector Storage

Embeddings and associated metadata are stored in the vector database.

### Step 5 — Query Processing

When a developer asks a question, the query is converted into an embedding.

### Step 6 — Retrieval

The system searches for code chunks that are semantically similar to the query.

### Step 7 — Context Construction

The retrieved code is assembled into context for the language model.

### Step 8 — Answer Generation

The LLM generates a response using the retrieved repository context.

---

##  Key Concepts Demonstrated

This project demonstrates practical implementation of:

* Retrieval-Augmented Generation (RAG)
* Semantic search
* Vector databases
* Embeddings
* LLM application development
* Code parsing
* Repository indexing
* Information retrieval
* Backend API development
* Dependency graphs
* AI-assisted software engineering

---

##  Use Cases

###  Developers

Quickly understand unfamiliar codebases.

###  Software Engineers

Reduce the time required to navigate large repositories.

###  Students

Learn how real-world software projects are structured.

###  Code Review

Find relevant implementations and dependencies.

###  Debugging

Locate potentially relevant components for a reported issue.


---

##  Current Status

 **Under active development**

The current implementation focuses on building the core Codebase RAG pipeline, including repository ingestion, code processing, retrieval, vector storage, LLM integration, and the Streamlit interface.

---

##  Why This Project?

Codebase RAG explores how **RAG systems can move beyond document question-answering and become useful developer tools**.

The goal is to build an AI Software Engineer capable of understanding the structure and implementation of a real software repository and helping developers navigate it efficiently.

---

# CodeLens
CodeLens is an AI-powered codebase assistant that helps developers understand, explore, and interact with code repositories. It uses code ingestion, semantic embeddings, and Qdrant vector search to retrieve relevant code context, then leverages the Groq API for LLM-generated answers. 
 07ac403185a209a693d26c4f71d8a9caf03ebf03

---

## Reliability, security, retrieval and Groq-only updates (0.4.1)

This version includes the following improvements:

- Hybrid retrieval: dense Qdrant similarity search combined with lexical identifier matching using reciprocal-rank fusion.
- Context construction: duplicate removal and a configurable character budget.
- Indexing: stable content-derived chunk IDs, repository identity metadata, and repository-scoped replacement of prior indexed points.
- Qdrant: no silent cloud-to-local or disk-to-memory fallback; existing vector dimensions are checked before indexing; chunk/embedding counts are validated.
- Parsing: Python, JavaScript and TypeScript grammar support is explicit; other advertised extensions currently use text chunking. Parse failures are counted and surfaced.
- API: request validation, required API-key protection for protected endpoints, local path allowlisting, GitHub HTTPS URL restrictions, sanitized analysis responses, and dependency-aware health reporting.
- Local profile credentials: PBKDF2-HMAC-SHA256 password hashes replace plaintext password persistence. The built-in demo account remains a demonstration-only convenience, not production identity management.
- Packaging: direct dependencies and development test dependencies are declared separately.

### Configuration

CodeLens uses **Groq only** for LLM generation. Set `GROQ_API_KEY` and `GROQ_MODEL` in `.env`. The default model is `openai/gpt-oss-20b`. Groq retired `llama-3.1-8b-instant` for standard developer/free access on 2026-08-16; its documented replacement is `openai/gpt-oss-20b`. Eligible enterprise accounts with a committed-spend agreement may set `GROQ_ALLOW_RETIRED_MODEL=true` if Groq still grants access to the retired ID.

Copy `.env.example` to `.env`. For local use, set `QDRANT_URL=local`. For Qdrant Cloud, set the cluster URL and API key. Cloud connection failures are intentionally surfaced rather than silently switching to an empty local database.

Before exposing the FastAPI service, set a strong `CODELENS_API_KEY` and configure `CODELENS_ALLOWED_ROOTS` to the specific directories the service may scan. The default allowed root is the current working directory. Only HTTPS GitHub repository URLs are accepted by the API.

### Run

```bash
pip install -r requirements.txt
cp .env.example .env
streamlit run ui/app.py
```

In another terminal:

```bash
uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Run the isolated tests with:

```bash
pytest -q
```

### Current limitations and operational notes

- Hybrid lexical retrieval scans up to 10,000 stored points per query. For very large repositories, move lexical search to a dedicated sparse-vector/BM25 index and use server-side fusion.
- Optional CrossEncoder reranking is available by setting `CODELENS_RERANKER_MODEL`; it is disabled by default because model loading increases memory and startup cost.
- The dependency graph is heuristic static import analysis, not a complete language-server or runtime dependency graph. Python and relative JavaScript/TypeScript imports are supported; dynamic imports and complex alias resolution may be missed.
- Tree-sitter structural extraction is enabled for Python, JavaScript and TypeScript when their grammar packages are installed. Other advertised extensions currently use text chunking.
- AI code review is advisory, limited to one selected source file (80 KB), and does not execute code or prove vulnerabilities.
- The SQLite indexing queue persists queued jobs and job history. Workers execute in-process on one application instance. A job interrupted while running is marked `interrupted` and must be submitted again; this is not a distributed queue.
- The Streamlit app remains a local/single-profile application. History is local and is not tenant-isolated. Do not expose it as a multi-user hosted service without adding per-user authorization and storage.
- Protected FastAPI endpoints require `CODELENS_API_KEY`. If it is empty, those endpoints are disabled with HTTP 503. Configure `CODELENS_ALLOWED_ROOTS` to the exact local directories the API may scan. Only standard HTTPS GitHub owner/repository URLs are accepted.
- Embedded local Qdrant uses a filesystem lock and is intended for one application process at a time. If Streamlit and FastAPI must run simultaneously, configure Qdrant Cloud or a Qdrant server instead of sharing the embedded local directory.
- Recreating a collection deletes all repositories stored in that collection. Use this only when you intend to rebuild the entire collection.
- Existing points created before repository metadata was added cannot be automatically attributed to a repository. For a clean migration, create a fresh collection or explicitly recreate the old collection once.
- Full real-service end-to-end validation requires installing the declared dependencies and providing Qdrant plus a Groq API key. The default automated suite is offline and uses fakes for those external services.


## Advanced workbench features

The workbench now includes additional modular pages:

- **Code Explorer** — browse local source files with line numbers; read-only.
- **Architecture** — static import-dependency graph for Python and common JavaScript/TypeScript imports.
- **AI Code Review** — LLM-assisted review of one selected source file (80 KB limit); code is not executed.
- **Background Jobs** — queue repository indexing and inspect in-process job status.

The indexing job API is available at `POST /jobs/index` and `GET /jobs/{job_id}`. Configure `CODELENS_API_KEY` before using protected endpoints. The SQLite queue records queued jobs across restarts; an active job interrupted during shutdown is marked `interrupted` and must be resubmitted. Use Redis + RQ/Celery for multi-instance deployments.

The original Dashboard, Index, Ask, History, Settings and About page workflows have been extracted into separate modules under `ui/pages/`. Shared authentication, history, dependency graph, code review and job-queue services live under `ui/services/`. The original monochrome theme is retained in `ui/styles/theme.css`.

See [`TEST_REPORT.md`](TEST_REPORT.md) for the exact offline test results and live-integration checks that still require your machine and credentials.

Retrieval evaluation utilities are available under `evaluation/`. Prepare a JSONL dataset with `question` and `relevant_files`, then run `python -m evaluation.run_benchmark --collection YOUR_COLLECTION --dataset your_queries.jsonl --k 5`. Metrics include Recall@K, Precision@K, MRR and nDCG@K.

---

## Advanced workflows

### Repository-wide AI review

Open **Code Review** and choose `Entire repository (bounded batch)` or `Selected files`.
The reviewer processes files individually (maximum 40 files and 250 KB per run), then
combines findings by severity. It does not execute repository code. Large repositories
should be reviewed in smaller selected-file batches.

### Interactive architecture and code navigation

The Architecture page groups large repositories by module. Select a file and use the
incoming/outgoing dependency controls to open related files in Code Explorer. Code Explorer
supports Python AST symbol navigation and lightweight declaration matching for common
JavaScript/TypeScript, Java, Go and Rust syntax, plus exact-text or regular-expression search.

### Retrieval and citation evaluation

The `evaluation/` package provides Recall@K, Precision@K, MRR and nDCG@K for a labeled
JSONL query set. Run:

```bash
python -m evaluation.run_benchmark --collection YOUR_COLLECTION --dataset evaluation/sample_queries.jsonl --k 5
```

Generated answers are also audited for inline citations of the form `[path/to/file.py:L10-L24]`.
The audit checks whether each cited path and line range overlaps a retrieved source chunk. This
is a grounding sanity check, not proof that every natural-language claim is correct. Maintain
representative labeled queries for each repository to measure retrieval quality over time.
