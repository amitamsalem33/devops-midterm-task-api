# AI usage log

AI assistance (Claude Code) was used as allowed by the course policy. Every
AI-suggested line was read, understood, tested, and can be explained by us.

| Area | What AI helped with | How we verified it ourselves |
|---|---|---|
| API tests | Drafting the meaningful tests in `tests/test_tasks_api.py` | Ran `python -m pytest -v` locally and in CI; all green |
| Dockerfile | Correct layer order (requirements before code) and `0.0.0.0` bind | `docker build` + `docker run` + `curl /health` = 200 |
| compose.yaml | `depends_on: condition: service_healthy`, named volume, `db` host | `docker compose up`, `ps` healthy, POST/GET persists across `down`/`up` |
| ci.yml | Workflow triggers and steps; adding docker build after the Dockerfile existed | Observed red runs (F1, F2) then green runs in the Actions tab |
| Failure experiments | Planning F1–F4 (what to break and why) | Reproduced each failure, read the error, applied and verified the fix |
| Docs | Structure of `ENGINEERING_DECISIONS.md` and README | Reviewed each decision against our own understanding before committing |

## Division of responsibility
- **yechielro** — Author of PR #1 (API tests + CI). Can explain the Docker/Compose work.
- **amitamsalem33** — Author of PR #2 (Dockerfile + Compose + PostgreSQL). Can explain the tests/CI work.
