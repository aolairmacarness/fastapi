# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

This is a workspace of unrelated projects tracked in one git repo, not a single application. There is no build, test or lint setup at the root. Each project has its own CLAUDE.md with commands and architecture. Read that file before working in a project, and run commands from inside the project's directory.

| Path | What it is | Guidance |
|---|---|---|
| `fast-microservice/microservice-fastapi-app-2026/` | Three FastAPI services (user, product, order), each with its own Postgres, run with Docker Compose | its `CLAUDE.md` |
| `py-spy/` | Vendored copy of the py-spy sampling profiler (Rust, Cargo) | its `CLAUDE.md` |
| `*.ipynb`, `finalNLP.pdf` | Standalone NLTK course notebooks (tokenization, stemming) and their course PDF | none; each notebook is self-contained (`pip install nltk`) |
| `FastAPI-The-Complete-Course/` | FastAPI course projects and Python refresher files | none |
| `fastship/` | FastShip shipment app with a FastAPI backend and React frontend | its `CLAUDE.md` |
| `fastapi-foundation/` | Scratch tutorial files (`main.py`, numbered lessons) | none |
| `01-chaimenu`, `02-pincode-lookup` | In-memory data (`data.py`), no database | none |
| `03-rangmanch-review`, `04-dabbe-wala` | SQL database via `database.py` (`create_tables()` called from a `lifespan` handler), routers in `routes/` | none |
| `05-kitab-exchange` | SQLModel + SQLite (`kitaab.db`), `auth.py`, `models/` package, `routes/` | none |
| `yatra-app` | Travel planner. `POST /plan` fans out to weather, places and currency services with `asyncio.gather`. `GET /plan/stream` serves SSE. `services/cache.py` is a process-local TTL dict cache. | none |
| `netra-vision` | Image upload to vision analysis (`services/vision.py`). Images are validated, resized, then saved to `uploads/`. | none |
| `vaken-contract-api` | Contract analysis. PDF/TXT upload, then Gemini analysis, stored in MongoDB (`docker-compose.yml`). Needs `MONGODB_URI` and `GEMINI_API_KEY`. | none |
| `rag` | PDF RAG using LangChain, OpenAI embeddings and Qdrant (`docker-compose.yml`, port 6333). | none |

## Running

Imports in the practice apps are flat, not package-relative. Code does `from routes.x import ...` and `from database import ...`. Run uvicorn from the directory that holds `main.py`, which is the project root for `01`–`05` and `fastapi-foundation`, and `app/` for `yatra-app`, `netra-vision`, `vaken-contract-api` and `rag`:

```bash
cd yatra-app/app && uvicorn main:app --reload     # or: fastapi dev main.py
cd 05-kitab-exchange && uvicorn main:app --reload
```

Infrastructure for the projects that need it:

```bash
docker compose up -d        # in rag/ (Qdrant) or vaken-contract-api/ (MongoDB)
python rag/app/index.py     # one-off: embeds app/data/sample.pdf into Qdrant (run from rag/app)
```

## Tests

The only practice-app test is `yatra-app/tests/test_stream_serialization.py`. It is a `unittest` file that inserts `yatra-app/app` into `sys.path` itself:

```bash
cd yatra-app && python -m unittest tests.test_stream_serialization
```

There is no lint or build tooling configured at the repo root.

## Workspace-level notes

- Subprojects are plain directories in this one repo, not git submodules. Commits from any subproject land in the root repo's history.
- The root `.gitignore` covers subproject artifacts: `py-spy/target/`, `py-spy/env/`, `.env*` files (except `.env.example`), Python caches, SQLite databases, and runtime `uploads/` folders. py-spy also has its own `.gitignore`. The FastAPI services do not, so add their ignore rules to the root file.
- The two original code projects do not depend on each other. py-spy can profile the FastAPI services as an external tool, but nothing in the repo wires them together.
- On macOS, py-spy needs root to attach to a process. See `py-spy/CLAUDE.md` for how to run it without root (in a Linux Docker container).
- `.env` files are gitignored and exist locally in `rag`, `netra-vision` and `yatra-app`. `*.db` files are also gitignored.
- API keys belong in the environment: `OPENAI_API_KEY` for `rag` and `netra-vision`, `WEATHER_API_KEY` and `EXCHANGE_RATE_API_KEY` for `yatra-app`.
- `04-dabbe-wala/main.py` registers `/health` with `app.get(...)` but without the `@` decorator, so that route is never registered.
- Some older projects use the deprecated `@app.on_event("startup")` (`05-kitab-exchange`, `vaken-contract-api`). The newer ones use `lifespan`.
