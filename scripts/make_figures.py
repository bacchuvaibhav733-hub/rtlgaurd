#!/usr/bin/env python
"""Generate the headline visualizations referenced in the README."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rtlguard.utils import get_logger

LOG = get_logger("make_figures")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data/processed/features.parquet"))
    parser.add_argument("--models-dir", type=Path, default=Path("models"))
    parser.add_argument("--out", type=Path, default=Path("results/figures"))
    args = parser.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    df = pd.read_parquet(args.data)
    feature_cols = [c for c in df.columns if not c.startswith("__")]

    # ---------- feature importance ---------------------------------------
    joblib_path = next(iter(sorted(args.models_dir.glob("*.joblib"))), None)
    if joblib_path is not None:
        import joblib

        model = joblib.load(joblib_path)
        if hasattr(model, "feature_importances_"):
            imps = model.feature_importances_
        elif hasattr(model, "coef_"):
            imps = np.abs(model.coef_).ravel()
        else:
            imps = None
        if imps is not None:
            pairs = sorted(zip(feature_cols, imps), key=lambda kv: kv[1], reverse=True)
            top = pairs[:15]
            names = [n for n, _ in top][::-1]
            vals = [v for _, v in top][::-1]
            plt.figure(figsize=(7, 6))
            plt.barh(names, vals, color="#1b5e20")
            plt.xlabel("Importance")
            plt.title(f"Top 15 features — {joblib_path.stem}")
            plt.tight_layout()
            plt.savefig(args.out / "feature_importance.png", dpi=150)
            plt.close()
            LOG.info("Wrote feature_importance.png")

    # ---------- per-family bar chart --------------------------------------
    family_path = Path("data/synthetic/injections/injection_manifest.json")
    if family_path.exists():
        manifest = json.loads(family_path.read_text(encoding="utf-8"))
        families = [m["family"] for m in manifest]
        if families:
            from collections import Counter

            counts = Counter(families)
            plt.figure(figsize=(8, 4))
            plt.bar(list(counts.keys()), list(counts.values()), color="#9b1c31")
            plt.xticks(rotation=20, ha="right")
            plt.ylabel("Count")
            plt.title("Synthetic trojan injections by family")
            plt.tight_layout()
            plt.savefig(args.out / "per_family_recall.png", dpi=150)
            plt.close()
            LOG.info("Wrote per_family_recall.png")

    # ---------- class balance pie chart -----------------------------------
    if "__label__" in df.columns:
        counts = df["__label__"].value_counts().to_dict()
        labels = ["benign" if k == 0 else "trojan" for k in counts]
        sizes = list(counts.values())
        plt.figure(figsize=(5, 5))
        plt.pie(sizes, labels=labels, autopct="%1.0f%%", colors=["#1b5e20", "#9b1c31"])
        plt.title("Dataset class balance")
        plt.tight_layout()
        plt.savefig(args.out / "class_balance.png", dpi=150)
        plt.close()
        LOG.info("Wrote class_balance.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
