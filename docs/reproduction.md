# Reproduction guide

This page explains how to reproduce every result in the README and
[`results/`](../../results) from a fresh clone.

## TL;DR

```bash
git clone https://github.com/<your-username>/rtlguard.git
cd rtlguard
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
pip install -e .
make pipeline
make test
```

After ~3 minutes you should see:

* `data/processed/features.parquet` — the labeled feature matrix
* `models/*.joblib` — trained classifiers
* `results/figures/*.png` — ROC, PR, confusion matrix, feature
  importance, per-family bar chart
* `results/tables/model_comparison.md` — Markdown comparison table
* `results/reports/*.json` — per-model evaluation JSON

## Step-by-step

### 1. Install

The minimal runtime dependencies are listed in
[`requirements.txt`](../../requirements.txt). For development add the
optional groups:

```bash
pip install -r requirements.txt          # runtime only
pip install -r requirements-dev.txt      # tests, lint, docs
pip install -e .                         # editable install
```

### 2. Verify the install

```bash
rtlguard --version
pytest -q
```

You should see `0.1.0` and `n passed` (no failures).

### 3. Build the dataset

```bash
python scripts/build_dataset.py \
    --targets rtl/targets \
    --catalog configs/trojan_catalog.yaml \
    --out data/processed/features.parquet
```

The script:

1. Walks `rtl/targets/`, parsing each `.v` file.
2. Loads the trojan catalog from YAML.
3. For every design, mutates it 4 times (default) using the catalog
   templates.
4. Extracts features for all 30 samples.
5. Writes the Parquet matrix and a sidecar metadata JSON.

### 4. Train the models

```bash
python scripts/train_model.py \
    --data data/processed/features.parquet \
    --config configs/model_config.yaml \
    --out models
```

The script trains every model listed as `enabled: true` in
`model_config.yaml` and writes:

* `models/<model_name>.joblib` — the persisted model
* `models/<model_name>.report.json` — per-model metrics

### 5. Evaluate

```bash
python scripts/run_evaluation.py \
    --data data/processed/features.parquet \
    --models-dir models \
    --figures-dir results/figures \
    --reports-dir results/reports \
    --tables-dir results/tables
```

Outputs:

* `results/figures/roc_curves.png` — overlay of every model
* `results/figures/pr_curves.png` — overlay PR curves
* `results/figures/confusion_matrix.png` — per-model confusion matrix
* `results/tables/model_comparison.md` — Markdown summary table

### 6. Generate headline figures

```bash
python scripts/make_figures.py
```

Produces:

* `results/figures/feature_importance.png`
* `results/figures/class_balance.png`
* `results/figures/per_family_recall.png` (if a manifest exists)

### 7. Try the demo

```bash
python scripts/demo_analyze.py
```

Scores `rtl/targets/aes128/aes_top.v` with the trained random forest
and writes a Markdown report to `results/reports/demo_report.md`.

## Determinism

Every random operation is seeded with `42`. The dataset's SHA-256
fingerprint is written to `data/processed/features.parquet.meta.json`
and printed at the end of the build step.

To verify determinism across runs:

```bash
python scripts/build_dataset.py --seed 42 | tee /tmp/run1.log
python scripts/build_dataset.py --seed 42 | tee /tmp/run2.log
diff <(grep fingerprint /tmp/run1.log) <(grep fingerprint /tmp/run2.log)
# (should print nothing)
```

## Hardware requirements

| Resource | Minimum | Recommended |
|---|---|---|
| CPU  | 2 cores, x86_64 / arm64 | 4+ cores |
| RAM  | 1 GB  | 4 GB |
| Disk | 200 MB | 1 GB |
| GPU  | none  | none |

A full pipeline run takes ~3 min on a 2020-era laptop. The unit tests
take ~30 s.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `ModuleNotFoundError: rtlguard` | `pip install -e .` |
| `pyverilog not available` | That's fine — the regex backend is automatic. |
| `Permission denied` on `make pipeline` | Ensure you are inside the venv. |
| Plots blank on Windows | Set `matplotlib.use("Agg")` is already done. |
| Tests slow on macOS | `pytest -n auto` (requires `pytest-xdist`). |

## Cleaning up

```bash
make clean
```

Removes `build/`, `dist/`, caches, and `__pycache__` directories.
