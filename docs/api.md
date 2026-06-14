# API reference

The Python API mirrors the CLI but is more convenient for embedding
RTLGuard in notebooks, custom tools, or larger pipelines.

## Top-level convenience functions

```python
from rtlguard import parse_design, extract_features, score_design

design = parse_design("rtl/targets/aes128/aes_top.v")
features = extract_features(design)
result = score_design(features, model_path="models/random_forest.joblib")
print(result)
# {'label': 0, 'probability': 0.05, 'verdict': 'benign', 'confidence': 0.95}
```

## `rtlguard.parser`

```python
from rtlguard.parser import parse_file, parse_text, available_backends
```

| Function | Returns | Notes |
|---|---|---|
| `parse_file(path, *, backend="auto")` | `Design` | Reads from disk |
| `parse_text(source, *, file_path="<string>", backend="auto")` | `Design` | In-memory source |
| `available_backends()` | `list[str]` | `[`pyverilog`, `regex`]` if both are present |

The `Design` dataclass exposes:

| Attribute | Type | Meaning |
|---|---|---|
| `file_path` | `str` | Source file path |
| `modules`   | `list[Module]` | All parsed modules |
| `top_module` | `Module | None` | Heuristic: largest module |
| `parse_backend` | `str` | `pyverilog` or `regex` |
| `source_hash` | `str` | SHA-256 of the source |

`Module` exposes convenience properties: `num_signals`, `num_registers`,
`num_always_blocks`, `num_assigns`, `num_instances`, `num_parameters`,
`num_ports`, `has_clock`, `has_reset`, and `raw_source`.

## `rtlguard.features`

```python
from rtlguard.features import FeatureExtractor, FeatureVector, FEATURE_NAMES
```

| Symbol | Description |
|---|---|
| `FEATURE_NAMES`           | Stable, ordered list of all canonical features |
| `FeatureExtractor`        | Stateless extractor; `extract(design) → FeatureVector` |
| `FeatureVector`           | `values`, `names`, `as_array()`, `as_dict()` |
| `fingerprint(design)`     | Stable content hash of a design's features |

## `rtlguard.trojans`

```python
from rtlguard.trojans import TrojanCatalog, TrojanInjector
from rtlguard.trojans.taxonomy import TrojanFamily, Severity
```

| Class | Method | Returns |
|---|---|---|
| `TrojanCatalog`  | `from_yaml(path)` | `TrojanCatalog` |
|                 | `by_id(id)` | `TrojanSpec | None` |
|                 | `by_family(family)` | `list[TrojanSpec]` |
| `TrojanInjector` | `inject(design, n=...)` | `(Design, InjectionRecord)` |
|                 | `inject_all(designs, out_dir=...)` | `list[InjectionRecord]` |

## `rtlguard.ml`

```python
from rtlguard.ml.dataset import Dataset, build_dataset_from_designs
from rtlguard.ml.models import available_models, build_model
from rtlguard.ml.train import Trainer, TrainConfig
from rtlguard.ml.evaluate import Evaluator, EvalReport
from rtlguard.ml.inference import score, score_batch
```

### Dataset

```python
ds = Dataset.from_parquet("data/processed/features.parquet")
ds.to_parquet("out.parquet")            # also writes .meta.json sidecar
print(ds.n_samples, ds.n_features, ds.class_balance)
```

### Models

```python
from rtlguard.ml.models import build_model

model = build_model("random_forest", n_estimators=200)
```

Available names: `logistic_regression`, `random_forest`,
`gradient_boosting`, `mlp`.

### Training

```python
from rtlguard.ml.train import Trainer, TrainConfig

cfg = TrainConfig(model_name="random_forest", out_dir="models")
result = Trainer(cfg).run(dataset)
print(result.test_metrics, result.cv_scores)
```

### Evaluation

```python
from rtlguard.ml.evaluate import Evaluator

report = Evaluator(model_path="models/random_forest.joblib",
                   figures_dir="results/figures").run(dataset)
print(report.classification_report)
print(report.feature_importances[:10])
```

### Inference

```python
from rtlguard.ml.inference import score

out = score(features, model_path="models/random_forest.joblib")
```

## `rtlguard.reporting`

```python
from rtlguard.reporting import Finding, ReportBuilder
from rtlguard.reporting import render_markdown_report, render_json_report, render_sarif_report
```

```python
finding = Finding(
    file_path="rtl/targets/aes128/aes_top.v",
    verdict="trojan",
    probability=0.92,
    confidence=0.94,
    explanation=["Detected a suspicious counter trigger"],
    top_features=[("trigger_keyword_count", 0.42)],
)
ReportBuilder(findings=[finding]).write("results/reports/demo")
# → results/reports/demo.md, .json, .sarif.json
```

## `rtlguard.utils`

* `get_logger(name)` — configured module logger
* `ensure_dir(path)` — `mkdir -p` wrapper
* `write_json(obj, path)` / `read_json(path)` — JSON IO
* `file_sha256(path)` / `stable_hash(obj)` — content hashes
* `env_flag(name, default=False)` — env-var boolean
