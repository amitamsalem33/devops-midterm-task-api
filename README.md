# Task API — Midterm (From Code to Green CI)

A small task-management REST API (FastAPI + SQLAlchemy) with the DevOps layer on
top: tests, lint, CI, a Dockerfile, and a Docker Compose stack with PostgreSQL.

## Prerequisites
- Python 3.11+
- Git
- Ubuntu on WSL2 / Linux / macOS
- Docker (for the Docker and Compose steps)

Run shell commands from the project root.

## 0. Get the code
```bash
git clone https://github.com/amitamsalem33/devops-midterm-task-api.git
cd devops-midterm-task-api
```

## 1. First run (local, SQLite)
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000/docs and http://127.0.0.1:8000/health .
First run creates `data/tasks.db` (SQLite). Stop with Ctrl+C.

Optional seed data (second terminal, venv active): `python -m app.seed`.

## 2. Tests & Lint
```bash
python -m pytest -v
python -m ruff check .
```

## 3. Docker build & run (SQLite)
```bash
docker build -t task-api:local .
docker run --rm -p 8000:8000 task-api:local
curl -i http://127.0.0.1:8000/health      # -> 200 {"status":"ok"}
```

## 4. Docker Compose (API + PostgreSQL)
```bash
cp .env.example .env        # then edit the POSTGRES_* values
docker compose up -d --build
docker compose ps           # db should become "healthy", api "Up" (give it ~5 s)

# Persistence check:
curl -i -X POST http://127.0.0.1:8000/tasks \
  -H 'Content-Type: application/json' -d '{"title":"Persist me"}'
curl -i http://127.0.0.1:8000/tasks       # task is listed

docker compose down         # no -v, so the volume (data) survives
docker compose up -d
curl -i http://127.0.0.1:8000/tasks       # task is STILL there
```
`docker compose down -v` deletes the named volume and all data — do not use it
during the persistence check.

## 5. API examples
```bash
curl -i http://127.0.0.1:8000/tasks
curl -i -X POST http://127.0.0.1:8000/tasks -H 'Content-Type: application/json' -d '{"title":"Review PR"}'
curl -i -X PATCH http://127.0.0.1:8000/tasks/1 -H 'Content-Type: application/json' -d '{"status":"done"}'
curl -i -X DELETE http://127.0.0.1:8000/tasks/1
```
See `docs/API_SPEC.md` for the full contract.

## 6. Troubleshooting
- **ModuleNotFoundError** — activate venv, install requirements, run from the project root.
- **Port busy** — stop the earlier server (Ctrl+C) or use `--port 8001`.
- **Container runs but not reachable** — uvicorn must bind `0.0.0.0` and the port must be mapped with `-p` (see failure F3).
- **API can't connect to DB in Compose** — host must be the service name `db`, and `db` must be healthy (see failure F4).
- **Data lost after restart** — a named volume is required; and don't run `down -v`.
- **`curl: (52) Empty reply` right after `compose up`** — the api container is still starting; wait a few seconds (or until `curl /health` answers) and retry.
- **`docker rmi` says the image is in use** — a stopped container still references it: `docker rm -f <container>` first.
- **404 on PATCH/DELETE** — the id does not exist; create a task first and check ids via `GET /tasks`.

## 7. Clone-clean check
On 2026-11-30 (Orios18) a fresh `git clone` into an empty folder was run following only
this README: sections 1–2 inside a clean `python:3.11` Linux container (11 tests passed,
ruff clean, `/health` OK), section 3 (`docker build` + `run` → `/health` 200) and section 4
(Compose: db healthy → POST → `down` → `up` → task still there). Details in
`evidence/MIDTERM_EVIDENCE.md`.

## Project docs
- `docs/API_SPEC.md` — API contract
- `docs/ENGINEERING_DECISIONS.md` — why each DevOps choice was made
- `evidence/MIDTERM_EVIDENCE.md` — E1–E6 evidence and F1–F4 experiments
- `AI_USAGE.md` — AI assistance log
