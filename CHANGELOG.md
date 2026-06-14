# Changelog

All notable changes to **RTLGuard** are documented in this file. The format
follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the
project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned
- GNN-based dataflow classifier
- FPGA bitstream side-channel features
- LLM-assisted natural-language explanations
- Trust-HUB benchmark integration

## [0.1.0] — 2026-06-14

### Added
- Initial public release of RTLGuard.
- Verilog parser with `pyverilog` + regex fallback (46 features).
- Trojan catalog with 8 families drawn from the Trust-HUB taxonomy.
- Synthetic trojan injector with deterministic, label-bearing output.
- scikit-learn training pipeline (LogReg, RandomForest, GradientBoosting, MLP).
- Reproducible `make pipeline` end-to-end script.
- CLI: `analyze`, `features`, `train`, `evaluate`, `synth-trojans`, `pipeline`.
- Reporting in Markdown, JSON, and SARIF formats.
- Reference Verilog designs: AES-128, UART TX/RX, sync FIFO, PicoRV32 subset.
- Trojan template library: 8 reference implementations.
- CI workflows: tests, docs, release, dependency review, codeql.
- Documentation: architecture, methodology, reproduction guide, API reference.
- Issue and PR templates, contributing guide, code of conduct, license.

### Notes
- This is the **first stable public release** and the basis for academic
  work and recruitment portfolios.
