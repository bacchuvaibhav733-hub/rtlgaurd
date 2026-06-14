#!/usr/bin/env python
"""Validate the processed dataset against the RTLGuard data contract."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rtlguard.utils import get_logger

LOG = get_logger("validate_dataset")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data/processed/features.parquet"))
    parser.add_argument("--max-class-imbalance", type=float, default=0.55)
    args = parser.parse_args()

    if not args.data.exists():
        LOG.error("Dataset not found: %s", args.data)
        return 1

    df = pd.read_parquet(args.data)
    feature_cols = [c for c in df.columns if not c.startswith("__")]
    if "__label__" not in df.columns:
        LOG.error("Missing required column __label__")
        return 1

    n = len(df)
    n_features = len(feature_cols)
    n_pos = int((df["__label__"] == 1).sum())
    n_neg = int((df["__label__"] == 0).sum())
    pos_frac = n_pos / n if n else 0.0
    neg_frac = n_neg / n if n else 0.0

    issues: list[str] = []
    if n < 8:
        issues.append(f"too few samples ({n})")
    if n_features < 10:
        issues.append(f"too few features ({n_features})")
    if abs(pos_frac - 0.5) > args.max_class_imbalance - 0.5:
        issues.append(f"class imbalance too large (positive fraction={pos_frac:.2f})")

    nan_count = int(df[feature_cols].isna().sum().sum())
    if nan_count:
        issues.append(f"{nan_count} NaN values in feature matrix")

    print(f"[OK] Dataset: {n} samples, {n_features} features, "
          f"{n_pos} trojan / {n_neg} benign (pos={pos_frac:.2f})")
    if issues:
        print("[WARN] Issues:")
        for i in issues:
            print(f"  - {i}")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
