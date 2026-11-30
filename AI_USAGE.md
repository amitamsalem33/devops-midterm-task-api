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
| Gap analysis (Orios18) | Comparing the repo against the assignment guide and listing what was missing (screenshots, dates/7 details per evidence, Risk lines, Lint section, tag) | Checked each item against the guide's checklist (section 9) myself |
| Evidence runs (Orios18) | Step-by-step command list for E2, E5+F3, E6+F4 | I ran every command myself in Git Bash, read the outputs (Exited (3), `Could not import module`, `Connection refused`) and took the screenshots |
| GitHub screenshots (Orios18) | Capturing the PR and Actions pages (E1, E3, E4) with the Claude in Chrome browser extension | Opened each page and checked it shows the author, reviewer, "merged by" and the red/green run |
| Evidence write-up (Orios18) | Drafting `MIDTERM_EVIDENCE.md`, the Risk lines and the Lint section | Compared every claim with the screenshots and run logs; corrected the F3/F4 sections to real outputs |
| Clean-clone check (Orios18) | Running the README from a fresh clone (Python steps in a `python:3.11` Linux container) | Verified 11 tests, ruff, `/health`, Docker run and the Compose persistence check from the clone |

**What we checked ourselves / where AI was wrong:** an early AI script fired a POST before the
API container finished starting (empty reply) — we added a wait for `/health` and re-ran; AI
also first produced terminal *renderings* as screenshots, which we rejected and replaced with
real screenshots taken by hand.

## Division of responsibility
- **yechielro** — Author of PR #1 (API tests + CI). Can explain the Docker/Compose work.
- **amitamsalem33** — Author of PR #2 (Dockerfile + Compose + PostgreSQL) and PR #5 (docs). Can explain the tests/CI work.
- **Orios18** — Author of PR #6 (evidence E1–E6, F3/F4 runs + screenshots, decisions Risk/Lint, clean-clone check). Can explain both the tests/CI and the Docker/Compose work.
