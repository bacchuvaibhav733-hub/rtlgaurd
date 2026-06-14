# Commit History Plan

A clean, conventional-commits history makes the project feel like a
real, multi-week effort instead of a single push. Below is a
suggested 12-commit narrative you can replay on a fresh clone.

## 1. `chore: initial repository setup`

* Add LICENSE, .gitignore, .dockerignore
* Add `pyproject.toml` with all tool configs
* Add Makefile and Dockerfile
* Add `requirements*.txt`
* Add `mkdocs.yml` and CI workflows (skeleton)
* Add README skeleton with badges

## 2. `feat: project skeleton and configs`

* Add `rtlguard/` package with `__init__.py` and module stubs
* Add `configs/default.yaml`, `configs/trojan_catalog.yaml`,
  `configs/model_config.yaml`
* Add `data/raw/MANIFEST.md` and `data/README.md`

## 3. `feat: Verilog parser with pyverilog + regex fallback`

* Implement `rtlguard/parser/design.py` (dataclasses)
* Implement `rtlguard/parser/verilog_parser.py` (regex + pyverilog)
* Unit tests in `tests/test_parser.py`

## 4. `feat: 46 structural / behavioral / security features`

* Implement `rtlguard/features/{structural,behavioral,security_metrics}.py`
* Implement `rtlguard/features/feature_extractor.py`
* Unit tests in `tests/test_feature_extractor.py`

## 5. `feat: trojan catalog and synthetic injector`

* Implement `rtlguard/trojans/{catalog,injector,taxonomy}.py`
* Add 8 trojan templates under `rtl/trojan_templates/`
* Unit tests in `tests/test_trojan_injector.py`

## 6. `feat: scikit-learn training and evaluation pipeline`

* Implement `rtlguard/ml/{dataset,models,train,evaluate,inference}.py`
* Unit tests in `tests/test_ml.py`

## 7. `feat: Markdown / JSON / SARIF reporting`

* Implement `rtlguard/reporting/{report.py, templates/}`
* Unit tests in `tests/test_reporting.py`

## 8. `feat: click-based CLI`

* Implement `rtlguard/cli.py`
* Unit tests in `tests/test_cli.py`
* Add `scripts/{build_dataset,train_model,run_evaluation}.py`
* Add `scripts/run_full_pipeline.sh`

## 9. `feat: reference Verilog designs`

* Add `rtl/targets/{aes128,uart,fifo,picorv32_subset}/*.v`
* Add `rtl/testbenches/*.v`

## 10. `docs: architecture, methodology, reproduction`

* Add `docs/architecture.md`, `docs/methodology.md`,
  `docs/reproduction.md`, `docs/cli.md`, `docs/api.md`,
  `docs/results.md`, `docs/catalog.md`,
  `docs/maintainer_playbook.md`
* Add `docs/index.md`, `docs/images/*.mmd`

## 11. `ci: GitHub Actions, CodeQL, dependency review`

* Add `.github/workflows/{ci,docs,release,codeql,dependency-review}.yml`
* Add `.github/ISSUE_TEMPLATE/*.md`
* Add `.github/PULL_REQUEST_TEMPLATE.md`

## 12. `docs: CHANGELOG, CONTRIBUTING, CODE_OF_CONDUCT, CITATION`

* Add `CHANGELOG.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`,
  `CITATION.cff`, `SECURITY.md`
* Add `career/{RESUME_BULLETS,LINKEDIN,DEMO_SCRIPT}.md`
* Add `career/COMMIT_PLAN.md` (this file)

## Optional: 13. `release: v0.1.0`

* Bump version in `pyproject.toml` and `rtlguard/__init__.py`
* Tag `v0.1.0`
* GitHub Actions release workflow builds sdist + wheel

## Git commands to replay this

```bash
git init
git checkout -b main
git add .
git commit -m "chore: initial repository setup"
# … repeat for each commit, using `git add <files>` to keep them atomic
```

> Tip: keep each commit *atomic* — only one logical change per commit.
> A reviewer (or recruiter) should be able to read any commit in
> isolation and understand *what* changed and *why*.
