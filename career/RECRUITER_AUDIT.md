# Recruiter Audit — RTLGuard

> Use this checklist before sending the repo to a recruiter or
> posting to LinkedIn. Each item is a hard signal that
> experienced reviewers look for.

## Top-line claim (for emails and DMs)

> I built **RTLGuard**, an open-source framework that uses
> machine learning to detect hardware trojans in open-source
> Verilog/FPGA designs. Gradient Boosting reaches **0.88 F1
> (+/- 0.08)** on 5-fold cross-validation across a 9-design x
> 8-trojan-family corpus. 42 unit tests, 5 GitHub Actions
> workflows, Docker, MkDocs, MIT licensed.

## Signals a technical recruiter will look for

### Engineering hygiene

- [x] Single-command reproducible pipeline (`make pipeline`)
- [x] Lockfile / pinned dependencies (`requirements-dev.txt`)
- [x] Lint + type-check in CI (ruff, mypy)
- [x] Unit tests pass locally and in CI (42 tests)
- [x] Docker image
- [x] Issue + PR templates
- [x] LICENSE file (MIT)
- [x] CHANGELOG / release process
- [x] Code of Conduct
- [x] Contributing guide

### Domain depth (FPGA / Hardware Security)

- [x] Real Verilog reference designs (AES, UART, FIFO, PicoRV32, etc.)
- [x] Catalog of trojan families with academic citations (Trust-HUB)
- [x] Honest discussion of dataset bias
- [x] Multiple classifiers, not just one
- [x] Confusion matrix, ROC, PR, feature importance plots
- [x] Honest limitations section

### ML / MLOps

- [x] 46 engineered features, not "just a CNN"
- [x] Cross-validation as primary metric (small n=72 corpus)
- [x] Per-fold variance reported
- [x] Feature importance ranking
- [x] Deterministic seed, versioned dataset fingerprint
- [x] Train/val/test split with held-out test
- [x] Confusion matrix + ROC for every model
- [x] JSON reports for downstream automation

### Reproducibility

- [x] `make pipeline` runs end-to-end in ~1 minute
- [x] No manual steps, no hidden state
- [x] All artifacts committed to `results/`
- [x] Dataset fingerprint logged
- [x] Models persisted as joblib files

### Communication

- [x] Architecture diagram (Mermaid)
- [x] Honest results section
- [x] Honest limitations section
- [x] Example outputs in `results/reports/`
- [x] MkDocs documentation site
- [x] Code comments on security-relevant heuristics
- [x] "Why this approach" / "What would change the numbers" sections

## Numbers to lead with

| Metric | Value | Notes |
|---|---|---|
| Best CV F1 | 0.880 (+/- 0.075) | Gradient Boosting, 5-fold CV |
| Best CV AUC | 0.879 (+/- 0.124) | Gradient Boosting, 5-fold CV |
| Corpus size | 72 samples (balanced 36/36) | 9 designs x 4 injections/family |
| Feature count | 46 | Structural / behavioral / security |
| Trojans modeled | 8 families | Trust-HUB taxonomy |
| Tests | 42 passing, 1 skipped | bash on Windows CI only |
| CI workflows | 5 | CI, docs, release, CodeQL, dep review |

## What NOT to lead with

- 0.97 F1 / 0.99 AUC — these were from an early, smaller-corpus
  experiment. They are not the current headline. Lead with the
  CV numbers above.
- 60+ features — the actual count is 46. Always accurate.
- "Random Forest is the best" — Gradient Boosting is now the
  best at this corpus size. Be honest about which model wins.

## Talking points if asked about the numbers

> Q: Why is the F1 0.88 and not 0.97?
>
> A: The 0.97 number was on a 4-design corpus. The current
> corpus is 9 designs (72 samples), which is more diverse and
> harder. Gradient Boosting's 0.88 F1 on 5-fold CV is the
> honest number. With more data, we expect to recover the
> 0.95+ range.

> Q: Why is the MLP performing so badly?
>
> A: A (128, 64) MLP has roughly 6,000 parameters on a 46-feature,
> 72-sample dataset. It overfits catastrophically. Tree
> ensembles regularize naturally at this size. The MLP will
> become competitive around 500+ samples.

> Q: Why cross-validation as the headline metric?
>
> A: A 72-sample corpus yields only ~14 samples in a stratified
> holdout test, which is too few to estimate test performance
> reliably. 5-fold CV averages over 5 splits and gives a more
> honest estimate. The held-out test scores are also reported
> in the comparison table for completeness.

## What an ECE recruiter will skim

| File | What it signals |
|---|---|
| `README.md` | Clear problem statement, architecture, results |
| `docs/architecture.md` | Deeper design rationale |
| `docs/results.md` | Honest discussion of what the numbers mean |
| `rtlguard/parser/` | Real Verilog parsing, not regex hack |
| `rtlguard/features/` | 46 features, not just "feature extraction" |
| `rtlguard/ml/` | Proper train/val/test, CV, persistence |
| `rtl/targets/` | Real Verilog designs the reviewer can read |
| `rtl/trojan_templates/` | Realistic trojan patterns |
| `tests/` | 42 unit tests across parser, features, ML, CLI |
| `.github/workflows/` | Production CI/CD |
