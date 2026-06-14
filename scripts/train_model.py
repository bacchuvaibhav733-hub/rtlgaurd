#!/usr/bin/env python
"""Train one or more models on the labeled feature dataset.

The default invocation trains every model listed in
``configs/model_config.yaml`` and writes per-model artifacts under
``models/``.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rtlguard.ml.dataset import Dataset
from rtlguard.ml.models import available_models
from rtlguard.ml.train import Trainer, TrainConfig
from rtlguard.utils import get_logger

LOG = get_logger("train_model")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data/processed/features.parquet"))
    parser.add_argument("--out", type=Path, default=Path("models"))
    parser.add_argument("--config", type=Path, default=Path("configs/model_config.yaml"))
    parser.add_argument("--models", nargs="*", default=None,
                        help="Subset of models to train (default: all enabled)")
    args = parser.parse_args()

    dataset = Dataset.from_parquet(args.data)
    cfg_doc = yaml.safe_load(args.config.read_text(encoding="utf-8")) or {}
    selected = args.models or [m for m, c in cfg_doc.items() if c.get("enabled", True)]
    selected = [m for m in selected if m in available_models()]

    results = []
    for name in selected:
        params = cfg_doc.get(name, {}).get("params", {})
        LOG.info("Training %s", name)
        cfg = TrainConfig(model_name=name, model_params=params, out_dir=str(args.out))
        res = Trainer(cfg).run(dataset)
        results.append({
            "model": res.model_name,
            "test_metrics": res.test_metrics,
            "cv_scores": res.cv_scores,
            "train_time_s": res.train_time_s,
        })
    out_json = args.out / "all_models_summary.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(results, indent=2), encoding="utf-8")
    LOG.info("Wrote summary to %s", out_json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
