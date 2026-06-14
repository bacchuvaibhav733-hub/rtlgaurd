# Demo Script — RTLGuard

> A 5-minute walkthrough of RTLGuard for an interviewer or technical
> mentor. Designed to be screen-shared with the repo open.

## Setup (T-5 minutes)

```bash
git clone https://github.com/<your-username>/rtlguard.git
cd rtlguard
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
pip install -e .
```

The pipeline takes ~1 minute to run end-to-end on a modern laptop.

## Walkthrough

### 1. The problem (30 seconds)

> Hardware trojans are an under-discussed risk in the open-source
> hardware ecosystem. RTLGuard is a reproducible, open-source attempt
> to apply machine learning to detect them.

### 2. The architecture (1 minute)

Open `README.md` and scroll to the architecture diagram. Walk through
the four stages:

1. **Parse** — pyverilog with regex fallback
2. **Feature extract** — 46 structural/behavioral/security metrics
3. **Train** — 4 scikit-learn classifiers with 5-fold CV
4. **Report** — Markdown / JSON / SARIF output

### 3. The trojan catalog (30 seconds)

Open `configs/trojan_catalog.yaml`. Show the 8 families drawn from
the published Trust-HUB taxonomy.

### 4. Run the pipeline (90 seconds)

```bash
make pipeline
```

This runs:
- `build_dataset.py` — produces 72 samples (9 designs x 4 injections
  per trojan family x 2 classes, balanced)
- `train_model.py` — trains 4 classifiers
- `run_evaluation.py` — produces the comparison table
- `make_figures.py` — produces plots
- `demo_analyze.py` — scores a sample design and writes a report

### 5. The results (60 seconds)

Open `results/tables/model_comparison.md`.

> Gradient Boosting reaches 0.88 F1 with the lowest standard
> deviation on 5-fold cross-validation. Logistic Regression is a
> strong interpretable baseline. Random Forest and MLP are
> high-variance at this corpus size.

Open `results/figures/roc_curves.png` and
`results/figures/feature_importance.png`.

### 6. Try it on a new design (60 seconds)

```bash
rtlguard analyze rtl/targets/aes128/aes_top.v --report-md /tmp/report.md
```

Show the human-readable report. Highlight:
- Trojan score (0-1)
- Top contributing features
- Confidence interval

### 7. The honest limitations (30 seconds)

> The corpus is 72 samples — small for ML. The numbers are honest
> cross-validation scores, not inflated holdout claims. With 10x
> more data, all four models would become more stable.

## Key talking points

| # | Topic | Numbers to mention |
|---|---|---|
| 1 | Problem space | Hardware trojans, supply chain, OpenTitan |
| 2 | Architecture | 4 stages, pyverilog, 46 features, scikit-learn |
| 3 | Trojan catalog | 8 families, Trust-HUB taxonomy |
| 4 | Results | GB 0.88 F1 CV, LR 0.75, RF 0.55, MLP 0.48 |
| 5 | Engineering | 42 tests, 5 CI workflows, Docker, MkDocs, SARIF |
| 6 | Features | 46 across structural / behavioral / security |
| 7 | Future | More data, AST features, active learning |

## Lead with honesty

> **Do not** lead with 0.97 F1 / 0.99 AUC. Those numbers were from
> an early, smaller-corpus experiment. The current headline number
> is **0.88 F1 on 5-fold CV** — honest, defensible, and reproducible.

## Questions to expect

| Question | Where the answer lives |
|---|---|
| Why Gradient Boosting over Random Forest at n=72? | Per-fold CV variance in `model_comparison.md` |
| Why does MLP fail so badly? | Parameter count (~6k) vs sample count (72) |
| How do you know the trojans are realistic? | `configs/trojan_catalog.yaml` (Trust-HUB taxonomy) |
| What features would you add next? | AST-based: control flow, dominance frontiers |
| How do you handle class imbalance? | Already balanced (36/36); see `build_dataset.py` |
| Can this run in CI? | Yes — `make pipeline` is idempotent and tested |
| Why not deep learning? | Not enough data; classical ML is the right tool here |
