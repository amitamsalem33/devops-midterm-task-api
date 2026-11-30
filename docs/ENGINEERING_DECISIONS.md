# Engineering Decisions

For each major building block (Git/Review, Testing, CI, Dockerfile, Compose,
PostgreSQL, Volume — plus Lint) we record:
**Goal → Choice → Reason → Risk → Verification → Best practice.**

---

## 1. Git & Review
- **Goal:** Integrate changes safely, with a real review trail (no self-merge).
- **Choice:** Feature branches + Pull Requests into `main`; the *partner* reviews
  and merges. No self-approval, no self-merge, no force-push.
- **Reason:** `main` stays always-green; every change is seen by a second person
  before it lands.
- **Risk:** self-approval / self-merge or a force-push would remove the review and
  the evidence trail; a merge recorded *before* the review weakens it (happened once on
  PR #2 — documented in `evidence/MIDTERM_EVIDENCE.md`).
- **Verification:** PR #1 (tests+CI) authored by yechielro, reviewed and merged by
  amitamsalem33. PR #2 (Docker+Compose) authored by amitamsalem33, reviewed and
  merged by yechielro. Each PR shows two different people as Author and Reviewer,
  a green CI check, and a "merged" state.
- **Best practice:** Small, focused PRs; descriptive commit messages.

## 2. Testing
- **Goal:** Catch regressions in the API contract automatically.
- **Choice:** `pytest` with FastAPI's `TestClient` over an isolated in-memory
  SQLite DB (`tests/conftest.py`), with meaningful tests on top of the smoke tests.
- **Reason:** Tests assert the *real* contract from `docs/API_SPEC.md`
  (success 201, bad input 422, status update 200, 404), not just the smoke tests.
- **Risk:** tests that only check status codes can pass while the data is wrong, and
  tests that hit the real DB would be flaky and dirty `data/tasks.db`. Mitigation: we
  also assert response bodies and re-read state after PATCH/DELETE, on an isolated DB.
- **Verification:** `python -m pytest -v` green locally and in CI (E2, E4).
- **Best practice:** Isolated test DB so tests never touch `data/tasks.db`;
  one behaviour per test; cover both happy and error paths.

## 3. CI (GitHub Actions)
- **Goal:** Run lint + tests + an image build automatically on every change.
- **Choice:** `.github/workflows/ci.yml` on `pull_request` and `push` to `main`;
  steps = checkout, setup Python 3.11, install, ruff, pytest, docker build.
- **Reason:** A red/green signal on each PR lets the reviewer trust the change;
  building the image in CI proves the Dockerfile still works.
- **Risk:** CI only *builds* the image, it never runs it — a container that crashes at
  startup (F3) still gives a green CI. Adding the docker build step before a Dockerfile
  exists would make every run red.
- **Verification:** Deliberately broken changes produced red runs (F1, F2) and the
  fixes produced green runs (E3, E4). The docker build step was added only *after*
  the Dockerfile existed, so CI never failed for a missing Dockerfile.
- **Best practice:** Build the image but do **not** push it anywhere (no secrets,
  no Docker Hub); pin action versions (`@v4`, `@v5`).

## 4. Dockerfile
- **Goal:** Produce a reproducible image that runs the API.
- **Choice:** `python:3.11-slim`; copy `requirements.txt` → `pip install` →
  copy `app`; `CMD uvicorn app.main:app --host 0.0.0.0 --port 8000`.
- **Reason:** Installing dependencies *before* copying the code keeps that layer
  cached (deps change rarely, code often). If `RUN pip install` runs before
  `COPY requirements.txt`, the build fails outright — this is exactly F2.
- **Risk:** `RUN pip install` before `COPY requirements.txt` fails the build (F2). A
  wrong module or port in `CMD` builds fine but fails at runtime (F3). `COPY . .` before
  installing is *not* a build error, only a cache anti-pattern.
- **Verification:** `docker build` + `docker run -p 8000:8000` + `curl /health`
  returns 200 (E5). F2 proved that breaking the layer order fails the build.
- **Best practice:** Slim base image, `--no-cache-dir`, a `.dockerignore` that
  excludes `.venv`, `*.db`, `.git`, `.env`; bind to `0.0.0.0`; no secrets baked in.

## 5. Compose
- **Goal:** Run the API and its database together with one command.
- **Choice:** `compose.yaml` with `api` (built from the Dockerfile) and `db`
  (PostgreSQL 16) on Compose's default network.
- **Reason:** The API must not start before the DB is ready, so `api` uses
  `depends_on: { db: { condition: service_healthy } }`.
- **Risk:** without the healthcheck + `service_healthy`, the API can start before
  Postgres accepts connections and crash on startup. Missing `.env` values would start
  the stack with empty credentials.
- **Verification:** `docker compose up -d --build`; `docker compose ps` shows
  `db` healthy; POST then GET `/tasks` works against Postgres (E6).
- **Best practice:** Credentials from a local `.env` (git-ignored) with a
  committed `.env.example`; services talk by service name, not localhost.

## 6. PostgreSQL
- **Goal:** Back the API with a real database inside the stack.
- **Choice:** `DATABASE_URL=postgresql+psycopg://USER:PASSWORD@db:5432/DBNAME`,
  where `db` is the Compose **service name**.
- **Reason:** Inside the api container, `localhost` points back at the api
  container, not the database — using it is the F4 failure. The service name
  resolves to the db container over the Compose network.
- **Risk:** `localhost` as DB host → connection refused (F4); committing `.env` would
  leak the password; `/health` returning 200 does not prove the DB works.
- **Verification:** `docker compose logs api` shows a clean startup; POST/GET
  `/tasks` persists rows (E6). F4 proved that `localhost` breaks the connection.
  `/health` alone does **not** prove DB connectivity.
- **Best practice:** No hard-coded credentials in code; pass them via environment.

## 7. Named Volume
- **Goal:** Keep PostgreSQL data across container restarts.
- **Choice:** A named volume `pgdata` mounted at `/var/lib/postgresql/data`.
- **Reason:** Without it, data lives only in the container layer and is lost when
  the container is recreated.
- **Risk:** `docker compose down -v` (or no volume at all) deletes every task.
- **Verification:** POST a task, `docker compose down` (no `-v`), `up -d` again,
  GET `/tasks` — the task is still there (E6). `down -v` would wipe it.
- **Best practice:** Never run `down -v` when you need to keep data.

## 8. Lint (Ruff)
- **Goal:** Catch real code errors (undefined names, unused imports/variables, syntax
  problems) before review, the same way locally and in CI.
- **Choice:** Kept the starter's Ruff config in `pyproject.toml`: `line-length = 100`,
  rules `E4, E7, E9, F`; run as `python -m ruff check .` locally and as a CI step that
  runs *before* the tests.
- **Reason:** `F` (Pyflakes) + the `E4/E7/E9` subset of pycodestyle flag actual bugs and
  syntax/IO errors with almost no false positives, so a red lint step always means
  something real. We did not enable pure style rules (e.g. full `E`, `I` import order)
  to avoid noisy diffs in a short project.
- **Risk:** a narrow rule set misses style issues (formatting, import order); unused
  code is still caught by `F`.
- **Verification:** `ruff check .` → `All checks passed!` locally (E2) and in every CI run.
- **Best practice:** same command and config locally and in CI; lint fails the pipeline
  early (cheaper than a failing test or build).
