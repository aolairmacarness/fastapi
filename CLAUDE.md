# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

This is a workspace of unrelated projects tracked in one git repo, not a single application. There is no build, test or lint setup at the root. Each project has its own CLAUDE.md with commands and architecture. Read that file before working in a project, and run commands from inside the project's directory.

| Path | What it is | Guidance |
|---|---|---|
| `fast-microservice/microservice-fastapi-app-2026/` | Three FastAPI services (user, product, order), each with its own Postgres, run with Docker Compose | its `CLAUDE.md` |
| `py-spy/` | Vendored copy of the py-spy sampling profiler (Rust, Cargo) | its `CLAUDE.md` |
| `*.ipynb`, `finalNLP.pdf` | Standalone NLTK course notebooks (tokenization, stemming) and their course PDF | none; each notebook is self-contained (`pip install nltk`) |

## Workspace-level notes

- Subprojects are plain directories in this one repo, not git submodules. Commits from any subproject land in the root repo's history.
- The root `.gitignore` covers subproject artifacts: `py-spy/target/`, `py-spy/env/`, `.env*` files (except `.env.example`) and Python caches. py-spy also has its own `.gitignore`. The FastAPI services do not, so add their ignore rules to the root file.
- The two code projects do not depend on each other. py-spy can profile the FastAPI services as an external tool, but nothing in the repo wires them together.
- On macOS, py-spy needs root to attach to a process. See `py-spy/CLAUDE.md` for how to run it without root (in a Linux Docker container).
