# Contributing to RTLGuard

🎉 Thank you for taking the time to contribute! RTLGuard is an
open-source hardware-security project and we welcome bug reports, feature
proposals, documentation improvements, trojan-catalog entries, and PRs.

> **By participating you agree to abide by the
> [Code of Conduct](CODE_OF_CONDUCT.md).**

## How can I contribute?

* 🐛 **Report a bug** — use the *Bug report* issue template.
* 💡 **Propose a feature** — use the *Feature request* template.
* ❓ **Ask a question** — use the *Question* template.
* 🛡️ **Add a trojan family** — use the *Trojan catalog addition* template.
* 🛠️ **Submit a code change** — open a pull request (see template).

## Development setup

```bash
git clone https://github.com/<your-username>/rtlguard.git
cd rtlguard
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
pip install -e .
pre-commit install            # optional, enables git hooks
```

## Pull request workflow

1. Fork the repository and create a topic branch.
   ```bash
   git checkout -b feat/my-improvement
   ```
2. Make focused commits with [Conventional Commits](https://www.conventionalcommits.org/)
   prefixes (`feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `chore:`).
3. Run the quality gates locally:
   ```bash
   ruff check rtlguard tests scripts
   ruff format --check rtlguard tests scripts
   mypy rtlguard
   pytest tests/ -v --cov=rtlguard
   bash scripts/run_full_pipeline.sh
   ```
4. Update the [CHANGELOG](CHANGELOG.md) and any relevant docs.
5. Open a PR using the PR template; reference the issue it closes.

## Code style

- Python 3.10+, type hints on public APIs.
- 100-character line length (enforced by `ruff` and `black`).
- Public functions and classes use **docstrings** (NumPy or Google style).
- Every public module has a one-line header docstring.
- Tests live under `tests/` and follow `test_*.py` naming.

## Architecture conventions

| Layer | Module | Responsibilities |
|---|---|---|
| Parsing | `rtlguard.parser`     | Verilog → AST/design object |
| Features | `rtlguard.features`  | Pure compute, no I/O |
| Trojans | `rtlguard.trojans`    | Catalog, taxonomy, injection |
| ML | `rtlguard.ml`         | Dataset, training, evaluation, inference |
| Reporting | `rtlguard.reporting` | Markdown / JSON / SARIF |
| CLI | `rtlguard.cli`        | `click` commands, glue only |

Each layer depends **only** on layers above it. No upward imports.

## Adding a new trojan family

1. Add a YAML entry to [`configs/trojan_catalog.yaml`](configs/trojan_catalog.yaml).
2. Add a reference template to [`rtl/trojan_templates/`](rtl/trojan_templates/).
3. Extend the test cases in [`tests/test_trojan_injector.py`](tests/test_trojan_injector.py).
4. Re-run `make pipeline` and update [`docs/results.md`](docs/results.md).
5. Open a PR using the *Trojan catalog addition* template.

## Release process

Maintainers follow [`docs/maintainer_playbook.md`](docs/maintainer_playbook.md):
bump the version, update the changelog, tag `vX.Y.Z`, push — GitHub Actions
builds and publishes the sdist/wheel via the `release` workflow.

## License

By contributing you agree that your contributions are licensed under the
[MIT License](LICENSE).
