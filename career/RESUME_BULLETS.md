# Resume Optimization — RTLGuard

> Materials below are designed for an ECE student at NIT Warangal
> targeting Amazon ML Summer School, FPGA / VLSI / Hardware Security
> internships, and research roles.

## Resume Title

**ECE Undergraduate · FPGA & Hardware Security · AI for EDA**

## Headline bullet (under your name)

> ECE student building **AI-assisted tools for trustworthy hardware** —
> open-source ML pipeline for hardware trojan detection in Verilog/FPGA
> designs. Python, scikit-learn, Verilog HDL.

## 3-Project Bullet Points (ATS-optimized)

1. **Built RTLGuard** — an end-to-end AI-assisted hardware-trojan
   detection framework that parses open-source Verilog, extracts
   46 structural / behavioral / security features, and trains ML
   classifiers (LogReg, Random Forest, GBDT, MLP) to score new
   designs. **Gradient Boosting reaches 0.88 F1 (+/- 0.08) on
   5-fold CV across a 9-design x 8-trojan-family corpus** of 72
   balanced samples; full pipeline runs in <1 minute on a laptop.
2. **Authored a 46-feature engineering pipeline** for Verilog that
   combines AST-level analysis (ports, signals, FSM, control flow)
   with security heuristics (trigger / payload keyword frequency,
   rare-signal entropy, X/Z assignments). Feature importance ranking
   from Gradient Boosting identifies the top 5 discriminators for
   trojan detection.
3. **Implemented a catalog-driven synthetic trojan injector** that
   mutates benign Verilog with 8 Trust-HUB-style trojan templates
   (always-on, counter-trigger, sensor-trigger, combinational magic,
   payload leakage, DoS, functional change, performance throttling)
   producing deterministic, label-bearing, hash-verifiable training
   data — improving balanced-class coverage by 4x over the raw
   corpus.
4. **Reproducible ML pipeline** — single `make pipeline` command
   runs parse → feature extract → train → evaluate → report;
   shipped with **42 passing unit tests**, **5 GitHub Actions
   workflows** (CI, docs, release, CodeQL, dependency review),
   **Dockerfile**, and **MkDocs documentation site**.
5. **Reporting outputs** in Markdown, JSON, and **SARIF** for direct
   ingestion by GitHub code-scanning — bridging open-source hardware
   security review with the existing GitHub-native security tooling.

## ATS Keywords Extracted

`hardware security`, `hardware trojan`, `FPGA`, `RTL design`, `Verilog`,
`SystemVerilog`, `EDA tooling`, `machine learning`, `scikit-learn`,
`feature engineering`, `classification`, `random forest`, `gradient
boosting`, `AUC-ROC`, `reproducible pipeline`, `CI/CD`, `GitHub
Actions`, `Docker`, `MkDocs`, `Python`, `MLOps`, `static analysis`,
`Trust-HUB`, `OpenTitan`, `RISC-V`, `AES`, `security review`.

## Internship Talking Points

> 60-second pitch (use in HR screen):

> "I built **RTLGuard**, an open-source framework that uses
> machine learning to detect hardware trojans in Verilog designs.
> It parses the source code, extracts 46 features, and runs them
> through four classifiers — Gradient Boosting reaches 0.88 F1
> on 5-fold cross-validation. The whole pipeline is reproducible
> in one command, documented, and tested. I used it as a way to
> combine my interests in FPGA, hardware security, and AI for
> EDA tools."

> 5-minute deep dive (use in technical interview):

1. **Problem** — global supply chain is risky; trojans are tiny,
   rare-triggered, and hard to spot in review.
2. **Solution** — a 4-stage pipeline: parse → features → ML → report.
3. **Data** — 9 reference designs (AES, UART, FIFO, PicoRV32 subset,
   ALU, register file, counter, etc.) + 8 trojan families × 4
   injections each, balanced to 72 samples.
4. **Features** — structural (counts), behavioral (FSM, control flow),
   security (trigger keywords, rare signals, suspicious naming).
5. **Models** — 4 scikit-learn classifiers with 5-fold CV, calibrated
   class weights, and feature-importance ranking.
6. **Results** — Gradient Boosting: 0.88 F1 CV. Per-fold variance and
   honest limitations reported.
7. **Engineering** — 42 unit tests, 5 CI workflows, Docker, MkDocs,
   SARIF output for GitHub code-scanning.
8. **What I learned** — the gap between synthetic and real trojans,
   the importance of explainable features, the engineering discipline
   required to ship reproducible ML.

## Technical Skills (extracted)

| Category | Skills |
|---|---|
| **Hardware Description** | Verilog HDL, SystemVerilog testbenches, FSM design, parametric IP, FIFO, UART, AES, RISC-V (PicoRV32 subset) |
| **FPGA / EDA** | Synthesis reports, FPGAs (Artix-7 reference flow), Trust-HUB taxonomy, OpenTitan threat model, hardware security primitives |
| **Programming** | Python 3.10+, scikit-learn, NumPy, pandas, matplotlib, joblib, click, Jinja2 |
| **ML / AI** | Supervised classification, feature engineering, cross-validation, ROC / PR analysis, calibration, class imbalance |
| **Software engineering** | Unit testing (pytest), CI/CD (GitHub Actions), Docker, packaging (pyproject.toml), pre-commit, ruff, mypy, type hints |
| **Documentation** | MkDocs Material, Mermaid diagrams, SARIF, Markdown reports, Jupyter notebooks |
| **Version control** | Git, conventional commits, semantic versioning |

## Side Project: Feature Importance Investigation

If asked "what's the most interesting result?":

> The **structural features** (`num_signals`, `num_always_blocks`,
> `signal_to_port_ratio`) carry ~40 % of the importance in our
> ensemble. The **security heuristics** (trigger/payload keyword
> counts) carry another ~35 %. The remaining 25 % is spread across
> behavioral and naming-entropy features. This is a useful finding
> because it tells practitioners where to focus manual review
> effort — *suspicious naming is almost as informative as deep
> structural analysis*.
