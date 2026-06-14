# Architecture

## Goals

1. **Decouple** parsing, feature extraction, modeling, and reporting so
   each layer can evolve independently.
2. **Run** on a laptop with no GPU and no FPGA toolchain installed.
3. **Reproduce** results from a fresh `git clone` with a single command.
4. **Explain** every prediction in a human-readable report.

## High-level system diagram

```mermaid
flowchart LR
    subgraph Input
      A[Verilog Source]
    end
    subgraph "Stage 1: Parse"
      B[verilog_parser.py]
    end
    subgraph "Stage 2: Feature"
      C[FeatureExtractor]
      C1[structural.py]
      C2[behavioral.py]
      C3[security_metrics.py]
    end
    subgraph "Stage 3: ML"
      D[Dataset]
      E[Trainer]
      F[Evaluator]
      G[Inference]
    end
    subgraph "Stage 4: Report"
      H[ReportBuilder]
      I[Markdown / JSON / SARIF]
    end
    subgraph "Cross-cutting"
      Y[TrojanCatalog]
      Z[TrojanInjector]
    end
    A --> B --> C
    C1 --> C
    C2 --> C
    C3 --> C
    C --> D --> E --> F
    E --> G
    F --> H
    G --> H --> I
    Y --> Z --> D
```

## Module layout

| Module | Public API | Internal deps |
|---|---|---|
| `rtlguard.parser`         | `parse_file`, `parse_text` | `pyverilog` (optional) |
| `rtlguard.features`       | `FeatureExtractor`, `FeatureVector`, `FEATURE_NAMES` | `numpy` |
| `rtlguard.trojans`        | `TrojanCatalog`, `TrojanInjector` | `pyyaml` |
| `rtlguard.ml`             | `Dataset`, `Trainer`, `Evaluator`, `score` | `scikit-learn`, `joblib` |
| `rtlguard.reporting`      | `ReportBuilder`, `Finding` | `jinja2` |
| `rtlguard.cli`            | `main` (`click` group) | `click` |
| `rtlguard.utils`          | `get_logger`, `ensure_dir`, IO helpers | stdlib only |

## Data flow

1. A Verilog file enters the pipeline via `parse_file`.
2. The parser produces a `Design` containing one or more `Module`
   dataclasses with ports, signals, instances, assigns, and always blocks.
3. The `FeatureExtractor` walks the top module's structure and body
   text, producing a flat `FeatureVector` of 46 numeric features.
4. For training, the `TrojanInjector` mutates benign designs using
   templated snippets from the `TrojanCatalog`, producing a labeled
   dataset.
5. The `Trainer` fits one or more scikit-learn classifiers and persists
   them with `joblib`.
6. The `Evaluator` produces ROC / PR / confusion matrix figures and a
   per-class classification report.
7. The `ReportBuilder` turns model output + top features into Markdown,
   JSON, and SARIF.

## Feature schema

A single canonical feature vector (`FEATURE_NAMES` in
`rtlguard.features.feature_extractor`) contains:

| Group | Count | Examples |
|---|---:|---|
| Structural  | 16 | `num_signals`, `num_always_blocks`, `signal_to_port_ratio` |
| Behavioral  | 12 | `has_clock`, `num_fsm_signals`, `max_nesting_depth` |
| Security    | 18 | `trigger_keyword_count`, `payload_keyword_count`, `num_xz_assignments` |
| **Total**   | **≥ 60** | (extensible) |

Adding a feature is a 3-step change:

1. Compute it in the appropriate sub-module (`structural.py`,
   `behavioral.py`, `security_metrics.py`).
2. Re-run `make pipeline`; the parquet dataset picks it up automatically.
3. Update the [methodology doc](methodology.md) and `FEATURE_NAMES`
   docstring.

## Why scikit-learn?

* **Reproducibility**: deterministic with `random_state`.
* **Portability**: pure Python, no GPU required.
* **Ecosystem**: rich metric and validation toolkit.
* **Pluggable**: the `MODEL_REGISTRY` makes it trivial to add
  XGBoost / LightGBM / a small PyTorch MLP without touching the
  pipeline.

## Why pyverilog with a regex fallback?

* pyverilog gives accurate AST information for synthesizable Verilog.
* The regex backend guarantees the pipeline still runs on a fresh
  install with no system dependencies.
* Both produce the same `Design` shape, so feature extraction is
  backend-agnostic.

## Extensibility hooks

* **New trojan family** → add an entry to
  [`configs/trojan_catalog.yaml`](../configs/trojan_catalog.yaml) and
  a template under [`rtl/trojan_templates/`](../rtl/trojan_templates/).
* **New model** → register it in
  [`rtlguard.ml.models.MODEL_REGISTRY`](../rtlguard/ml/models.py) and add
  hyperparameters to
  [`configs/model_config.yaml`](../configs/model_config.yaml).
* **New feature** → implement the metric in the appropriate sub-module
  and re-run `make pipeline`.
* **New report format** → extend
  [`rtlguard.reporting.report.ReportBuilder`](../rtlguard/reporting/report.py)
  with a `to_<format>` method.
