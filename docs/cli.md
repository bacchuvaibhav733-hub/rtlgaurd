# CLI reference

The `rtlguard` command is installed by `pip install -e .`. Run
`rtlguard --help` for the top-level menu.

## Global options

| Flag | Description |
|---|---|
| `--version` | Print the installed version and exit. |
| `--help`    | Show help for a subcommand. |

## `analyze` — score a single design

```bash
rtlguard analyze path/to/design.v --model models/random_forest.joblib \
                                 --report-md report.md
```

| Option | Required | Default | Description |
|---|:---:|---|---|
| `VERILOG_FILE` (positional) | ✅ | — | Path to a Verilog/SystemVerilog file |
| `--model`                   | ✅ | — | Path to a trained `joblib` model |
| `--report-md`               | ❌ | — | Write a Markdown report to this path |
| `--top-k`                   | ❌ | 8  | Number of top features to surface |

## `features` — extract features only

```bash
rtlguard features rtl/targets/ --csv features.csv
```

| Option | Required | Default | Description |
|---|:---:|---|---|
| `PATH` (positional) | ✅ | — | File or directory to process |
| `--csv`             | ❌ | — | Write a CSV instead of JSON to stdout |

## `train` — train a single model

```bash
rtlguard train --data data/processed/features.parquet \
               --config configs/model_config.yaml \
               --out models \
               --model random_forest
```

| Option | Required | Default | Description |
|---|:---:|---|---|
| `--data`    | ✅ | —  | Parquet dataset |
| `--config`  | ❌ | —  | Model config YAML |
| `--out`     | ❌ | `models` | Output directory |
| `--model`   | ❌ | `random_forest` | Model name from the registry |

## `evaluate` — evaluate a trained model

```bash
rtlguard evaluate --model models/random_forest.joblib \
                  --data data/processed/features.parquet \
                  --figures-dir results/figures
```

## `synth-trojans` — generate synthetic trojans

```bash
rtlguard synth-trojans --catalog configs/trojan_catalog.yaml \
                       --targets rtl/targets/ \
                       --out data/synthetic
```

## `pipeline` — run the end-to-end pipeline

```bash
rtlguard pipeline --config configs/default.yaml
```

Equivalent to:

```bash
bash scripts/run_full_pipeline.sh --config configs/default.yaml
```

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Success |
| 1 | Generic error (missing file, bad argument) |
| 2 | Validation warning (e.g. dataset imbalance) |
| 3+ | Reserved for future use |
