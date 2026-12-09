# Contributing

## Getting started

1. Fork and clone the repository.
2. Follow **[deployment.md](deployment.md)** to run the stack locally.
3. Branch from `main`:

   ```bash
   git checkout -b feature/your-feature-name
   ```

For the full day-to-day Git process, see **[git-workflow.md](git-workflow.md)**.

## Development

```bash
python -m venv .venv
source .venv/bin/activate   # Linux/macOS
pip install -r requirements.txt -r requirements-dagster.txt
make up
make test
```

For static checks (same as CI: `ruff`, `mypy`):

```bash
make lint
make typecheck   # needs Dagster installed — use the pip line above
```

## Guidelines

- Python **3.13+**
- Type hints on public functions; docstrings for modules and public APIs
- **`structlog`** for logging (not `print()`)
- Validate at boundaries with **Pydantic** schemas

## Tests and verification

- Add tests under `tests/`
- Before a PR: `make lint`, `make typecheck` (with `requirements-dagster.txt` installed as above), `make test`, and with Docker up, `make verify`

## Pull requests

- Rebase or merge `main` as needed
- Describe **what** changed and **why**
- One focused change per PR where possible
- Follow **[git-workflow.md](git-workflow.md)** for branch naming, commit message rules, and PR handling

## Issues

- Include repro steps, expected vs actual behaviour
- Mention OS, Docker, and Python versions

## Architecture decisions

Significant design choices should be recorded as an ADR in **`docs/decisions/`** (see existing ADRs for tone and structure).

## License

By contributing, you agree your contributions are licensed under the same terms as the project (**Apache-2.0**, see [LICENSE](../LICENSE)).
