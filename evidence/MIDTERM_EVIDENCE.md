# Midterm evidence — E1–E6 and F1–F4

Repository: `amitamsalem33/devops-midterm-task-api` (private).
Screenshots are in [`evidence/screenshots/`](screenshots/). Terminal screenshots were taken in
Git Bash on Windows 11 with Docker Desktop, from the project root
`~/Desktop/Git/devops-midterm-task-api`. GitHub screenshots are captures of the PR / Actions pages.
All times are local (UTC+02:00).

## Summary

| Evidence | Link / screenshot | Date | Student | What it proves |
|---|---|---|---|---|
| E1 PR + review | [PR #1](https://github.com/amitamsalem33/devops-midterm-task-api/pull/1) · [PR #2](https://github.com/amitamsalem33/devops-midterm-task-api/pull/2) · `E1_*.jpg` | 2026-11-29 | yechielro / amitamsalem33 | Two different Authors, review by the partner, green CI, merged by the non-author |
| E2 Local tests + lint | `E2_local_pytest_ruff.png` | 2026-11-30 | Orios18 | 11 tests pass, Ruff clean, run from the project root |
| E3 Failed CI (F1 + F2) | [F1 red run](https://github.com/amitamsalem33/devops-midterm-task-api/actions/runs/46279221155) · [F2 red run](https://github.com/amitamsalem33/devops-midterm-task-api/actions/runs/46279945881) · `E3_*.jpg` | 2026-11-29 | yechielro | CI goes red on a behaviour change (F1) and on a broken Dockerfile (F2) |
| E4 Fixed green CI | [F1 green run](https://github.com/amitamsalem33/devops-midterm-task-api/actions/runs/46279355358) · [F2 green run](https://github.com/amitamsalem33/devops-midterm-task-api/actions/runs/46280778673) · `E4_*.jpg` | 2026-11-29 | yechielro | The fix commits bring CI back to green |
| E5 Docker build + run + F3 | `E5_docker_build_run_health.png` · `E5_F3_broken.png` · `E5_F3_fixed.png` | 2026-11-30 | Orios18 | Image builds and serves `/health` = 200; F3 runtime failure diagnosed with `docker logs` and fixed |
| E6 Compose + PostgreSQL + F4 | `E6_compose_before_down.png` · `E6_compose_after_up.png` · `E6_F4_broken.png` · `E6_F4_fixed.png` | 2026-11-30 | Orios18 | API works on PostgreSQL; data survives `down`/`up` via the named volume; F4 diagnosed and fixed |

---

## E1 — Pull requests with mutual review

### PR #1 — API tests + CI
- **Date / Student:** 2026-11-29 / Author **yechielro**, Reviewer + Merger **amitamsalem33**
- **Link:** https://github.com/amitamsalem33/devops-midterm-task-api/pull/1
- **Screenshot:** `E1_PR1_review_merged.jpg`
- **Result:** amitamsalem33 approved with a substantive review (checks all four test
  categories, notes that tests also assert DB state, suggests an ordering test), then merged
  commit `7f56536`; "1 check passed".
- **Note (honest gap):** the PR was opened without a description ("No description provided").

### PR #2 — Dockerfile + Compose + Docker build in CI
- **Date / Student:** 2026-11-29 / Author **amitamsalem33**, Reviewer + Merger **yechielro**
- **Link:** https://github.com/amitamsalem33/devops-midterm-task-api/pull/2
- **Screenshots:** `E1_PR2_merged.jpg` (description + "yechielro merged"), `E1_PR2_review.jpg` (approval)
- **Result:** description explains what changed and how it was verified; yechielro merged
  commit `1888190` with "1 check passed" (green CI) and approved with a review comment.
- **Note (honest gap):** on GitHub the merge (~20 h before capture) happened *before* the
  formal approval (~19 h before capture) — the review was recorded after the merge instead of
  before it. CI was green at merge time and no one merged their own PR, but the intended order
  is **review → approve → merge**, which we follow for the remaining PRs.

### Later PRs
- PR #3 / PR #4 — F1 / F2 experiment branches (red → green), intentionally **not merged**.
- PR #5 — docs (Author amitamsalem33).
- PR #6 — evidence, screenshots and docs completion (Author **Orios18**, reviewer amitamsalem33).

---

## E2 — Local tests and lint
- **Date / Student:** 2026-11-30 14:00 / Orios18
- **Command:** `python -m pytest -v` and `python -m ruff check .` (from the project root)
- **Screenshot:** `E2_local_pytest_ruff.png`
- **Result:** `11 passed` (2 smoke + 9 new, covering success, invalid input, status change and
  404); `All checks passed!`
- **Failure cause / Fix:** none — baseline run.
- **Verification:** the same commands run in CI on every PR and push to `main`.

---

## E3 + E4 — F1: a test fails in CI (behaviour change)
- **Date / Student:** 2026-11-29 / yechielro
- **Branch / PR:** `experiment/f1-test-failure` — [PR #3](https://github.com/amitamsalem33/devops-midterm-task-api/pull/3) (not merged)
- **Break:** in `app/main.py` the default status of a new task was changed from `"todo"` to
  `"in_progress"` (application code, **not** the test).
- **Red run:** https://github.com/amitamsalem33/devops-midterm-task-api/actions/runs/46279221155 — `E3_F1_red_ci.jpg`
- **Result:** `2 failed, 9 passed` — `AssertionError: assert 'in_progress' == 'todo'` in
  `test_create_task_returns_201_with_todo_status` and
  `test_patch_task_with_invalid_status_returns_422`.
- **Root cause:** `docs/API_SPEC.md` requires new tasks to start as `todo`; the app now
  violated the contract, and the tests caught it.
- **Fix:** commit `c5cb474` restores `status="todo"`.
- **Verification:** green run https://github.com/amitamsalem33/devops-midterm-task-api/actions/runs/46279355358 — `E4_F1_green_ci.jpg`

## E3 + E4 — F2: Docker build fails in CI
- **Date / Student:** 2026-11-29 / yechielro
- **Branch / PR:** `experiment/f2-docker-build` — [PR #4](https://github.com/amitamsalem33/devops-midterm-task-api/pull/4) (not merged)
- **Break:** `RUN pip install -r requirements.txt` moved **before** `COPY requirements.txt .`
- **Red run:** https://github.com/amitamsalem33/devops-midterm-task-api/actions/runs/46279945881 — `E3_F2_red_ci.jpg`
- **Result:** step "Docker build smoke check" failed:
  `ERROR: Could not open requirements file: [Errno 2] No such file or directory: 'requirements.txt'`
  (`Dockerfile:14`).
- **Root cause:** each `RUN` only sees files already copied into the image; at that layer
  `requirements.txt` did not exist yet.
- **Fix:** commit `18ccddd` restores the order `COPY requirements.txt` → `RUN pip install` → `COPY app`.
- **Verification:** green run https://github.com/amitamsalem33/devops-midterm-task-api/actions/runs/46280778673 — `E4_F2_green_ci.jpg`
- **Distinction:** `COPY . .` *before* `pip install` is **not** a build error — the build
  succeeds, it only breaks layer caching (every code change reinstalls dependencies). That is
  a performance anti-pattern, not F2.

---

## E5 — Docker build, run, health (and F3)

### Build + run
- **Date / Student:** 2026-11-30 14:04 / Orios18
- **Commands:** `docker build -t task-api:local .` · `docker run -d --name task-api -p 8000:8000 task-api:local` · `docker ps` · `curl -i http://127.0.0.1:8000/health` · `docker logs task-api`
- **Screenshot:** `E5_docker_build_run_health.png`
- **Result:** build finished (layers `CACHED` — the requirements layer is reused because
  requirements did not change); container `Up`, port `0.0.0.0:8000->8000`;
  `HTTP/1.1 200 OK {"status":"ok"}`; uvicorn log shows `GET /health 200`.

### F3 — container builds but fails at runtime (local only)
- **Date / Student:** 2026-11-30 ~14:08–14:12 / Orios18
- **Break:** Dockerfile `CMD` changed from `app.main:app` to `app.mainx:app` (shown with `git diff Dockerfile`).
- **Observation (`E5_F3_broken.png`):** `docker build` **succeeds**; `docker ps -a` shows
  `Exited (3)`; `docker logs f3` → `ERROR: Error loading ASGI app. Could not import module "app.mainx".`;
  `curl /health` → `Failed to connect`.
- **Root cause:** the build only copies files and installs packages — it never imports the
  module. The wrong module name is only discovered when uvicorn starts, so the container exits.
  Our CI only *builds* the image, so CI would stay green here — F3 is a local-only experiment.
- **Fix:** `git checkout -- Dockerfile` (CMD back to `app.main:app`), rebuild, rerun.
- **Verification (`E5_F3_fixed.png`):** container `Up`, `curl /health` → `200 OK {"status":"ok"}`.

---

## E6 — Compose: API + PostgreSQL + named volume (and F4)

### Persistence check
- **Date / Student:** 2026-11-30 14:17–14:20 / Orios18
- **Before down (`E6_compose_before_down.png`):** `git check-ignore -v .env` → `.env` is
  git-ignored (no secrets in Git); `docker compose up -d --build` → volume
  `devops-midterm-task-api_pgdata` **Created**, `db` **Healthy** before `api` **Started**
  (`depends_on: condition: service_healthy`); `POST /tasks {"title":"Persist me"}` → `201`;
  `GET /tasks` → the task; `psql … SELECT * FROM tasks;` inside the `db` container shows the
  same row → data is really in PostgreSQL, not SQLite.
- **After down/up (`E6_compose_after_up.png`):** `docker compose down` (**without `-v`**)
  removed containers + network only; `docker volume ls` still lists
  `devops-midterm-task-api_pgdata`; after `docker compose up -d`,
  `GET /tasks` → `[{"id":1,"title":"Persist me","status":"todo"}]`.
- **Why:** PostgreSQL stores data in `/var/lib/postgresql/data`, which is mounted on the named
  volume; the volume's lifecycle is independent of the containers. `down -v` would delete it.

### F4 — API cannot reach the DB inside Compose (local only)
- **Date / Student:** 2026-11-30 ~14:24–14:26 / Orios18
- **Break:** in `compose.yaml`, `DATABASE_URL` host changed from `db` to `localhost`
  (shown with `git diff compose.yaml`).
- **Observation (`E6_F4_broken.png`):** `db` is `healthy` but `api` is `Exited (3)`;
  `docker compose logs api` → `psycopg.OperationalError: connection to server at "127.0.0.1",
  port 5432 failed: Connection refused` … `Application startup failed. Exiting.`
- **Root cause:** inside the api container, `localhost` is the api container itself — nothing
  listens on 5432 there. PostgreSQL runs in a separate container, reachable on the Compose
  network by its **service name** `db` (Compose DNS).
- **Fix:** `git checkout -- compose.yaml` (host back to `db`), `docker compose up -d`.
- **Verification (`E6_F4_fixed.png`):** `api` `Up`; `POST {"title":"After F4 fix"}` → `201`;
  `GET /tasks` returns both tasks — including the one from before F4 (volume intact).
- **Note:** `/health` alone would not reveal this class of problem in general, because
  `/health` does not query the DB; only GET/POST on `/tasks` proves DB connectivity.

---

## Clean-clone reproduction (M9)
- **Date / Student:** 2026-11-30 / Orios18
- Fresh `git clone` into an empty temporary folder, following **only** `README.md`:
  - §1–2 inside a clean `python:3.11` Linux container: venv → `pip install -r requirements-dev.txt`
    → `pytest` **11 passed** → `ruff check .` clean → uvicorn `/health` OK, `data/tasks.db` created.
  - §3: `docker build` + `docker run` → `/health` = `{"status":"ok"}`.
  - §4: `cp .env.example .env` → `docker compose up -d --build` → db healthy → POST →
    `down` → `up` → task still listed.
- Afterwards the temporary clone, its volume and image were removed.

---

## Division of responsibility

| Student | Branch / PR | Main contribution | Partner's component I can explain |
|---|---|---|---|
| yechielro | PR #1 `feature/tests-and-ci`; PR #3/#4 (F1, F2) | API tests, GitHub Actions CI, F1/F2 CI experiments; reviewed + merged PR #2 | Dockerfile, Compose + PostgreSQL, named volume |
| amitamsalem33 | PR #2 `feature/docker-compose`; PR #5 `feature/docs` | Dockerfile, .dockerignore, Compose + PostgreSQL, docker build in CI, engineering decisions + README; reviewed + merged PR #1 | API tests and the CI workflow |
| Orios18 | PR #6 `feature/evidence-and-polish` | E2/E5/E6 + F3/F4 runs and screenshots, E1/E3/E4 screenshots, evidence write-up, Risk + Lint sections in decisions, clean-clone check | Tests/CI (PR #1) and Docker/Compose (PR #2) |
