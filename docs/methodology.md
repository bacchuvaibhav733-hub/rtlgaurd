# Methodology

## Problem formulation

Given an unlabeled Verilog/SystemVerilog design `D`, predict whether `D`
contains a hardware trojan. We frame this as **supervised binary
classification** with the label set `{benign, trojan}`.

$$
\hat{y} = \arg\max_{y \in \{0, 1\}} P(y \mid f(D))
$$

where `f(·)` is the deterministic feature extractor and the
classifier is one of the registered models
(`LogisticRegression`, `RandomForest`, `GradientBoosting`, `MLP`).

## Dataset construction

We use **catalog-driven synthetic injection** rather than a public
benchmark for two reasons:

1. **Licensing**: most public trojan corpora (e.g. Trust-HUB) are
   restricted to non-commercial research use. A synthetic catalog with
   clear family metadata is more permissively licensed and citable.
2. **Coverage**: we can deliberately balance the eight trojan families
   to avoid the under-representation problem in the public corpora.

### Benign corpus

| Design | LOC | Domain |
|---|---:|---|
| `aes_top`         | ~70  | Crypto |
| `aes_sbox`        | ~50  | Crypto |
| `uart_tx`         | ~90  | Communication |
| `uart_rx`         | ~80  | Communication |
| `sync_fifo`       | ~60  | Storage |
| `picorv32_subset` | ~90  | CPU |

### Trojan injection

For each benign design we generate 4 mutated copies (configurable via
`--injections-per-design`). Each mutation:

1. Samples a trojan spec from the catalog.
2. Loads the corresponding template from `rtl/trojan_templates/`.
3. Splices the template into the design's raw body, with a unique
   `trojan_*` prefix on every injected identifier.
4. Records the injection in `data/synthetic/injection_manifest.json`.

### Class balance

Target: ~50/50 benign vs trojan. The `validate_dataset.py` script
asserts that the positive class fraction is between 0.45 and 0.55.

## Train / val / test split

| Split | Fraction | Seed | Stratified |
|---|---:|:---:|:---:|
| Train | 70 % | 42 | ✅ |
| Validation (CV folds) | 5× | 42 | ✅ |
| Test | 20 % | 42 | ✅ |

## Models

| Model | Hyperparameters |
|---|---|
| Logistic Regression | `C=1.0`, `max_iter=1000`, `class_weight=balanced` |
| Random Forest        | `n_estimators=300`, `max_depth=12`, `min_samples_leaf=2` |
| Gradient Boosting    | `n_estimators=200`, `max_depth=3`, `lr=0.05` |
| MLP                  | `[128, 64]`, ReLU, Adam, early stopping |

## Metrics

| Metric | Why |
|---|---|
| Accuracy        | Headline summary |
| Precision       | Cost of false alarms |
| Recall          | Coverage of real trojans |
| F1              | Precision/recall balance |
| ROC-AUC         | Threshold-independent separability |
| PR-AUC          | Better for imbalanced data |
| FPR @ 95% TPR   | Operational false-alarm budget |

## Reproducibility controls

* Global seed = 42 for `numpy`, `random`, and scikit-learn.
* All configs in YAML under `configs/`.
* Each pipeline run produces a `fingerprint` (SHA-256 of `X`, `y`,
  feature names) for the dataset and per-model artifacts.
* The `validate_dataset.py` script is a hard gate before publishing
  results.

## Threats to validity

* **Synthetic-vs-real gap.** Real-world trojans are stealthier than
  our templated injections; expect *lower* recall on real corpora.
* **Parser bias.** Some constructs (e.g. `generate`, complex macros)
  are best-effort; large designs with heavy preprocessing may need
  pyverilog.
* **Catalog coverage.** We model 8 families; novel / polymorphic
  trojans are out of scope.
* **Single-language.** Verilog/SystemVerilog only. VHDL and Chisel are
  future work.

## What is *not* measured

* **FPGA resource overhead** of running the detector on a target board
  (we run offline on a host).
* **Bitstream-level analysis** (post-synthesis side channels).
* **Adversarial robustness** against trojans specifically designed to
  evade the feature extractor — a known limitation we plan to address
  in v0.4.
