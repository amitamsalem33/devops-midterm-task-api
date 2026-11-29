# Midterm evidence

Links are filled in. Screenshot cells marked `[צילום]` still need an image saved
under `evidence/screenshots/` (e.g. `E3_F1_red_ci.png`).

| Evidence | Link / screenshot | Student | What it proves |
|---|---|---|---|
| E1 PR + review | [PR #1](https://github.com/amitamsalem33/devops-midterm-task-api/pull/1) · [PR #2](https://github.com/amitamsalem33/devops-midterm-task-api/pull/2) | both | Two Authors, mutual review, green CI, merged |
| E2 Local tests | `[צילום]` terminal: `pytest -v` + `ruff check .` | both | Tests + lint pass locally |
| E3 Failed CI | [F1 red run](https://github.com/amitamsalem33/devops-midterm-task-api/actions/runs/46279221155) · [F2 red run](https://github.com/amitamsalem33/devops-midterm-task-api/actions/runs/46279945881) | yechielro | CI fails on broken test / broken Docker build |
| E4 Fixed green CI | [F1 green run](https://github.com/amitamsalem33/devops-midterm-task-api/actions/runs/46279355358) · [F2 green run](https://github.com/amitamsalem33/devops-midterm-task-api/actions/runs/46280778673) | yechielro | CI green after the fix |
| E5 Docker build + health | `[צילום]` terminal: `docker build` + `docker run` + `curl /health` = 200 | amitamsalem33 | Image builds and serves /health = 200 |
| E6 Compose API + PostgreSQL | `[צילום]` terminal: `compose up`, `ps` healthy, POST/GET, survives `down`/`up` | amitamsalem33 | API works on Postgres; data survives via named volume |

## Failure experiments F1–F4

| Case | Branch / PR | What we broke | Root cause | Red evidence | Fix | Green evidence |
|---|---|---|---|---|---|---|
| F1 Test fails in CI | [PR #3](https://github.com/amitamsalem33/devops-midterm-task-api/pull/3) | default task status in `app/main.py` changed from `todo` | the test expects a new task to start as `todo`; changing the app behaviour (not the test) breaks it | [red run](https://github.com/amitamsalem33/devops-midterm-task-api/actions/runs/46279221155) | restore `status="todo"` | [green run](https://github.com/amitamsalem33/devops-midterm-task-api/actions/runs/46279355358) |
| F2 Docker build fails in CI | [PR #4](https://github.com/amitamsalem33/devops-midterm-task-api/pull/4) | `RUN pip install` placed before `COPY requirements.txt` | pip runs before the file is copied → `No such file or directory: 'requirements.txt'` | [red run](https://github.com/amitamsalem33/devops-midterm-task-api/actions/runs/46279945881) | restore correct layer order | [green run](https://github.com/amitamsalem33/devops-midterm-task-api/actions/runs/46280778673) |
| F3 Container runs but endpoint down (local) | local only | wrong CMD module `app.mainx:app` | module does not exist → uvicorn cannot load the ASGI app → container exits | see terminal log below | use correct module `app.main:app` | `curl /health` = 200 |
| F4 Compose API can't reach DB (local) | local only | `DATABASE_URL` host set to `localhost` instead of `db` | inside the api container `localhost` is the api itself, not Postgres → connection fails at startup | see terminal log below | use service name `db` as host | POST/GET works on Postgres |

### F3 — local terminal evidence
```
$ docker run -d --name f3 -p 8000:8000 task-api:local uvicorn app.mainx:app --host 0.0.0.0 --port 8000
$ docker ps -a --filter name=f3
f3: Exited (3)
$ curl --max-time 4 http://127.0.0.1:8000/health
curl: (7) Failed to connect ... Connection refused
$ docker logs f3
ERROR:    Error loading ASGI app. Could not import module "app.mainx".
# Fix: run with the correct module app.main:app -> /health = 200
```

### F4 — local terminal evidence
```
# compose override setting DATABASE_URL host to localhost (wrong)
$ docker compose up -d --build
$ docker compose logs api
api-1  | ERROR:    Traceback (most recent call last):
api-1  |     self._dbapi_connection = engine.raw_connection()
api-1  |   ... sqlalchemy connection to localhost:5432 fails (nothing listens there inside the api container)
# Fix: DATABASE_URL host = db (the Compose service name) -> api starts, POST/GET works
```

## Division of responsibility
| Student | Branch / PR | Main contribution | Partner's component I can explain |
|---|---|---|---|
| amitamsalem33 | PR #2 feature/docker-compose | Dockerfile, Compose + PostgreSQL, named volume, docker build in CI | API tests + CI workflow |
| yechielro | PR #1 feature/tests-and-ci | API tests, GitHub Actions CI, F1/F2 experiments | Dockerfile + Compose + PostgreSQL |
