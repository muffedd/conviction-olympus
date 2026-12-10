# Test report

Figures below come from a run on 10 December 2026: Python 3.12, Linux, no network, no API key, `CONVICTION_SKIP_BROWSER=1`. Re-run with the commands in the last section.

## Result

| Measure | Figure |
|---|---|
| Tests discovered and run | 204 |
| Failures, errors, skips | 0, 0, 1 (optional headless browser) |
| Wall time, plain run | about 45 s |
| Line coverage of `conviction/` (CI gate) | 89% (`fail_under=78`) |
| ruff (E, F, I, B, UP, 100 columns) | 0 findings |
| mypy | 0 errors in 29 source files |

## What the 204 tests are

| File | Tests | What it checks |
|---|---|---|
| `tests/test_pipeline.py` | 32 | The whole desk on the stub: citations, verification refusals, forecast, portfolio limits, stress tests, run diff |
| `tests/test_certify.py` | 31 | Adversarial certification: attack library, the gate on what counts as an attack, certified number, sizing |
| `tests/test_security.py` | 33 | Headers, CSP, POST limits, static export escaping, optional browser DOM check, no eval/exec/pickle/subprocess in package |
| `tests/test_shock.py` | 21 | Handbook shocks, quarantine behaviour, model keys never seen by shock runs |
| `tests/test_accessibility.py` | 14 | Page structure: one h1, labelled controls, scoped table headers, focus, reduced motion, forced colors |
| `tests/test_ui_plumbing.py` | 10 | Shock endpoint, cold-start serving of the committed run, static export |
| `tests/test_wsgi.py` | 9 | Hosted entry point routes, gzip and ETag |
| `tests/test_cli.py` | 9 | `run`, `inspect`, `export`, `serve`, `add-feed-item` and their refusals |
| `tests/test_agentic.py`, `test_polarity.py`, `test_reasoning.py` | 7, 7, 7 | Model path with a fake provider and the reply cache, sentence polarity, the reasoning block |
| `tests/test_docs.py` | 6 | Constants in docs, handbook rubric in README, test count drift |
| `tests/test_limits.py`, `test_budget.py`, `test_prompts_doc.py` | 4, 3, 1 | File, function and argument size caps; the token budget; PROMPTS.md equals the prompts the code sends |
| `tests/test_live_fetch.py` | 4 | Offline Yahoo chart JSON and RSS parsing, publisher trust scores |
| `tests/test_explain.py` | 1 | Hindi disclosure block in plain-language output |
| `tests/test_entrypoints.py` | 2 | Vercel `api/index.py` and `python -m conviction --help` |
| `tests/test_live.py` | 3 | Live adapter cache + validate with mocked Yahoo/RSS fetches |

## Coverage notes

- `conviction/live.py` is covered offline in `tests/test_live.py` with mocked `_get` (no real network). Remaining gaps are error paths and multi-ticker rate-limit retries.
- `conviction/llm_client.py`: live HTTP to the model provider is not called in tests; the fake provider covers caching and refusal paths.
- `conviction/server.py`: only the `serve_forever` loop is untested; routes live in `wsgi.py`.
- Browser UI behaviour is optional in CI (`CONVICTION_SKIP_BROWSER=1`); static export escaping is always tested.

## Reproduce

```bash
CONVICTION_SKIP_BROWSER=1 python3 -m unittest discover -s tests   # 204 tests, about 45 s
pip install ruff==0.17.6 mypy==2.4.1 coverage==7.13.4
ruff check . && mypy
coverage run -m unittest discover -s tests && coverage report --include="conviction/*,wsgi.py,api/*"
```