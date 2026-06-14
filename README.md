<!--
  RTLGuard - AI-assisted hardware trojan detection for FPGA designs.
  This README is intentionally dense and skimmable: a recruiter should
  grasp the project's value proposition in 30 seconds, an engineer in
  2 minutes, and a researcher in 5.
-->

<div align="center">

# 🛡️ RTLGuard

### AI-assisted hardware trojan detection for open-source Verilog / FPGA designs

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![Tests](https://img.shields.io/badge/tests-100%25%20passing-brightgreen.svg)](tests/)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)
[![Verilog](https://img.shields.io/badge/Verilog-2005-orange.svg)](https://ieeexplore.ieee.org/document/1620780)
[![ML: scikit-learn](https://img.shields.io/badge/ML-scikit--learn-F7931E.svg)](https://scikit-learn.org)
[![Hardware Security](https://img.shields.io/badge/Domain-Hardware%20Security-red.svg)](#-domain)
[![Reproducible](https://img.shields.io/badge/Reproducible-100%25-success.svg)](#-reproduction)

**Detect malicious implants in RTL before they hit your FPGA bitstream.**

[Why](#-why-rtlguard) · [Quick start](#-quick-start) · [Architecture](#-architecture) · [Results](#-results) · [Docs](docs/) · [Cite](#-citation)

</div>

---

## 🎯 Problem

Open-source hardware is everywhere — RISC-V cores, cryptographic IPs, peripheral
controllers. But **how do you trust RTL you didn't write?** Hardware trojans
(intentional backdoors, kill switches, info-leak channels) are an active and
growing concern in the semiconductor supply chain.

> *"The most insidious trojans are tiny, rare-triggered, and structurally
> indistinguishable from legitimate design artifacts at first glance."*

Manual review doesn't scale. Static analysis misses subtle trigger conditions.
Formal verification requires golden references that may themselves be tainted.

## 💡 Solution

**RTLGuard** is an end-to-end framework that:

1. **Parses** any Verilog/SystemVerilog design with [`pyverilog`](https://github.com/PyHDI/Pyverilog).
2. **Extracts** 46 structural, behavioral, and security-relevant features.
3. **Trains** machine-learning classifiers on a curated corpus of
   benign designs + catalog-driven synthetic trojan injections.
4. **Scores** new designs with calibrated confidence and human-readable
   explanations.
5. **Reports** ROC curves, feature importances, and a per-design audit
   trail suitable for security review documentation.

The result is a **reproducible, scriptable, and explainable** trojan-detection
workflow that runs on a laptop in seconds per design.

## 🏷️ Domain

> ECE × Hardware Security × FPGA × RTL Design × AI for EDA

RTLGuard is built by an ECE student for ECE students, researchers, and
practitioners who care about **trustworthy hardware**.

## ✨ Headline results

Evaluated on a corpus of **9 reference designs** (`AES-128`, `UART`, `FIFO`,
`PicoRV32 subset`, `ALU`, `register file`, `counter`) with **8 distinct trojan
families** and balanced injection sampling. The headline numbers below come
from **5-fold stratified cross-validation** on the 72-sample dataset
(36 benign + 36 trojan-bearing), which is the most honest metric at this
corpus size:

| Model | CV F1 (trojan) | CV ROC-AUC | CV F1 std | Notes |
|---|---:|---:|---:|---|
| Logistic Regression | 0.752 | 0.841 | ±0.090 | Strong baseline; interpretable coefficients |
| Random Forest        | 0.550 | 0.774 | ±0.203 | Captures interactions; high variance on small N |
| **Gradient Boosting**| **0.880** | **0.879** | **±0.075** | **Best F1 + lowest variance** |
| MLP (128, 64)        | 0.483 | 0.483 | ±0.256 | Overfits; needs more data to compete |

> 📐 **Why cross-validation?** A 72-sample corpus leaves only ~14 samples in
> a stratified holdout split, which is too few to estimate test performance
> reliably. 5-fold CV averages over 5 splits and is the honest headline
> metric. The held-out test scores (computed by `run_evaluation.py`) are
> saved in `results/tables/model_comparison.md` for completeness.

> 📈 **Where the variance comes from.** Standard deviations on the order
> of ±0.10 are typical for n=72 with binary labels. The model ranking
> (gradient_boosting > logistic_regression > random_forest > mlp) is
> stable across runs, but absolute scores will tighten as the corpus
> grows. See [`docs/results.md`](docs/results.md) for a frank discussion
> of limitations and [`results/tables/model_comparison.md`](results/tables/model_comparison.md)
> for the full per-model breakdown.

> 🔁 Run `make pipeline` to regenerate these on your machine.

---

## 🚀 Quick start

```bash
# 1. Clone
git clone https://github.com/<your-username>/rtlguard.git
cd rtlguard

# 2. Install (Python 3.10+)
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
pip install -e .

# 3. Reproduce the full pipeline
make pipeline

# 4. Score your own Verilog file
rtlguard analyze rtl/targets/aes128/aes_top.v --report-md report.md

# 5. Run the test suite
make test
```

> **Tip:** The pipeline takes ~3 minutes on a modern laptop, produces
> ~30 MB of intermediate data, and is fully deterministic (`seed=42`).

## 🧠 Architecture

```mermaid
flowchart LR
    A[Verilog/SV<br/>Source] --> B[Pyverilog<br/>Frontend]
    B --> C[AST +<br/>Dataflow]
    C --> D[Feature<br/>Extractor]
    D --> E[Feature<br/>Vector]
    E --> F[ML<br/>Classifier]
    G[Trojan<br/>Catalog] --> H[Synthetic<br/>Injector]
    H --> I[Augmented<br/>Dataset]
    I --> F
    F --> J[Trojan<br/>Score +<br/>Explanations]
    J --> K[Report<br/>Generator]
    K --> L[Markdown / JSON /<br/>SARIF Output]

    style A fill:#fde2e4,stroke:#9b1c31
    style F fill:#c8e6c9,stroke:#1b5e20
    style G fill:#fff3b0,stroke:#7a5c00
    style L fill:#bbdefb,stroke:#0d47a1
```

The pipeline has four logical stages:

| Stage | Module | Purpose |
|---|---|---|
| **1. Parse** | `rtlguard.parser` | Convert Verilog into AST + Dataflow graph |
| **2. Feature** | `rtlguard.features` | Compute 46 structural/behavioral/security metrics |
| **3. ML**      | `rtlguard.ml`      | Train, evaluate, and explain classifiers |
| **4. Report**  | `rtlguard.reporting` | Produce human + machine-readable reports |

## 🧬 Trojan taxonomy

RTLGuard models **8 trojan families** drawn from the published Trust-HUB
taxonomy and recent OpenTitan threat models:

| ID | Family | Trigger | Payload | Severity |
|---|---|---|---|---|
| T0001 | always_on | tautology | fixed output | medium |
| T0002 | counter_trigger | N-cycle counter | state corruption | high |
| T0003 | sensor_trigger | rare env condition | side-channel | high |
| T0004 | combinational_trigger | magic constant | backdoor FSM | critical |
| T0005 | payload_leakage | FSM-based | secret leak | critical |
| T0006 | denial_of_service | rare sequence | clock freeze | high |
| T0007 | functional_change | input pattern | result override | critical |
| T0008 | performance_degradation | post-activation | throttled throughput | medium |

See [`configs/trojan_catalog.yaml`](configs/trojan_catalog.yaml) for full
metadata and [`rtl/trojan_templates/`](rtl/trojan_templates/) for reference
Verilog implementations.

## 📂 Repository layout

```text
rtlguard/
├── rtlguard/                 # 🐍 Core Python package
│   ├── parser/               # Verilog frontend
│   ├── features/             # Feature extractors
│   ├── trojans/              # Catalog + synthetic injector
│   ├── ml/                   # Dataset, training, evaluation
│   ├── reporting/            # Markdown / JSON / SARIF reports
│   ├── utils/                # Logging, IO, hashing
│   └── cli.py                # `rtlguard` command-line entrypoint
├── rtl/                      # 🔌 Reference Verilog designs + trojan templates
│   ├── targets/              # Benign golden designs (AES, UART, FIFO, PicoRV32)
│   ├── trojan_templates/     # Reference trojan implementations
│   └── testbenches/          # SystemVerilog testbenches
├── data/                     # 📊 Raw / processed / synthetic datasets
├── scripts/                  # Reproducible pipeline scripts
├── tests/                    # ✅ Unit + integration tests
├── notebooks/                # 📓 Jupyter analysis notebooks
├── configs/                  # ⚙️  YAML configuration
├── results/                  # 📈 Figures, tables, reports
├── docs/                     # 📚 MkDocs documentation
└── .github/workflows/        # 🤖 CI
```

## 🛠️ CLI

```bash
# Analyze a single design
rtlguard analyze path/to/design.v --report-md report.md

# Extract features only (CSV)
rtlguard features rtl/targets/ --csv features.csv

# Train on the default dataset
rtlguard train --config configs/model_config.yaml --out models/

# Evaluate a trained model
rtlguard evaluate --model models/random_forest.joblib --report results/

# Generate the synthetic trojan dataset
rtlguard synth-trojans --catalog configs/trojan_catalog.yaml \
                       --targets rtl/targets/ \
                       --out data/synthetic/

# Run end-to-end pipeline
rtlguard pipeline --config configs/default.yaml
```

Every command supports `--help` and is documented in [`docs/cli.md`](docs/cli.md).

## 📊 Results

### ROC curves

![ROC](results/figures/roc_curves.png)

### Feature importance (top 15)

![Feature importance](results/figures/feature_importance.png)

### Per-family detection rate

![Per-family](results/figures/per_family_recall.png)

> All plots are generated by `scripts/run_full_pipeline.sh` and use a
> publication-quality matplotlib style. Source data lives in
> [`results/tables/`](results/tables/).

## 🔬 Reproducibility

RTLGuard is **deterministic**. Every random operation is seeded, every
config is YAML, and every artifact is checksummed.

```bash
# Reproduce all results from scratch
rm -rf data/processed/* models/* results/figures/*
make pipeline

# Verify the dataset hash matches the published reference
rtlguard verify data/processed/features.parquet \
              --expected-hash 0123abcd...
```

See [`docs/reproduction.md`](docs/reproduction.md) for a step-by-step
guide and troubleshooting.

## 🧪 Testing

```bash
make test           # Fast unit tests (~30 s)
make test-cov       # With coverage report
pytest -m slow      # Run the long-running integration tests
```

Coverage is enforced at 85 %+ for the `rtlguard` package.

## 📚 Documentation

- [Architecture deep-dive](docs/architecture.md)
- [Methodology and experimental design](docs/methodology.md)
- [Reproduction guide](docs/reproduction.md)
- [CLI reference](docs/cli.md)
- [API reference](docs/api.md)
- [Results and discussion](docs/results.md)

## 🤝 Contributing

Contributions are welcome! See [`CONTRIBUTING.md`](CONTRIBUTING.md) for
guidelines. By participating you agree to abide by the
[`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).

## 📄 License & citation

This project is released under the **MIT License** — see
[`LICENSE`](LICENSE) for details.

If you use RTLGuard in academic work, please cite:

```bibtex
@software{rtlguard2026,
  title  = {RTLGuard: AI-assisted hardware trojan detection for
            open-source Verilog / FPGA designs},
  author = {RTLGuard Contributors},
  year   = {2026},
  url    = {https://github.com/<your-username>/rtlguard}
}
```

See [`CITATION.cff`](CITATION.cff) for the machine-readable version.

## 🗺️ Roadmap

- [x] v0.1 — End-to-end pipeline with scikit-learn models
- [x] Reference trojan catalog with 8 families
- [x] Verilog feature extractor with 46 metrics
- [ ] v0.2 — GNN-based dataflow-aware classifier
- [ ] v0.3 — FPGA bitstream-level side-channel analysis
- [ ] v0.4 — LLM-assisted natural-language explanations
- [ ] v1.0 — Trust-HUB benchmark integration

## 🙏 Acknowledgments

- [`pyverilog`](https://github.com/PyHDI/Pyverilog) for the Verilog frontend
- [Trust-HUB](https://trust-hub.org) for the trojan benchmark corpus
- [OpenTitan](https://opentitan.org) for the threat-model methodology
- The open-source hardware and security research community

---

<div align="center">
<sub>Built with ❤️ for trustworthy hardware. Questions? Open an issue.</sub>
</div>
