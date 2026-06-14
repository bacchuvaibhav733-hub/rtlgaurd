#!/usr/bin/env python
"""Sample CLI invocation that produces a Markdown report for a target design.

Used by the README quick-start and the demo workflow:

    python scripts/demo_analyze.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rtlguard import parse_design, extract_features, score_design
from rtlguard.reporting.report import Finding, ReportBuilder


def main() -> int:
    target = Path("rtl/targets/aes128/aes_top.v")
    model_path = Path("models/random_forest.joblib")
    if not model_path.exists():
        print(f"⚠️  Model not found: {model_path}. Run `make pipeline` first.", file=sys.stderr)
        return 1

    design = parse_design(target)
    feats = extract_features(design)
    result = score_design(feats, model_path=str(model_path))

    finding = Finding(
        file_path=str(target),
        verdict=result["verdict"],
        probability=result["probability"],
        confidence=result["confidence"],
        explanation=[
            f"Model predicts verdict='{result['verdict']}' with probability {result['probability']:.3f}.",
            "Inspect top features for suspicious signal patterns.",
        ],
    )
    rb = ReportBuilder(findings=[finding], metadata={"model_name": model_path.stem})
    paths = rb.write(Path("results/reports/demo_report"))
    for p in paths:
        print(f"📝 {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
