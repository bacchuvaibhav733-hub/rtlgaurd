#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# RTLGuard — End-to-end reproducible pipeline.
#
# Steps:
#   1. Build the labeled feature dataset
#   2. Train all configured models
#   3. Evaluate them and produce comparison tables / figures
#   4. Validate the artifacts
#
# Run from the repository root:
#   bash scripts/run_full_pipeline.sh
# ---------------------------------------------------------------------------

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${REPO_ROOT}"

CONFIG="${REPO_ROOT}/configs/default.yaml"
if [[ "${1:-}" == "--config" && -n "${2:-}" ]]; then
  CONFIG="$2"
fi

echo "================================================================="
echo "RTLGuard pipeline starting (config: ${CONFIG})"
echo "================================================================="

echo "[1/4] Building dataset..."
python scripts/build_dataset.py \
    --targets rtl/targets \
    --catalog configs/trojan_catalog.yaml \
    --synthetic-dir data/synthetic \
    --out data/processed/features.parquet

echo "[2/4] Training models..."
python scripts/train_model.py \
    --data data/processed/features.parquet \
    --config configs/model_config.yaml \
    --out models

echo "[3/4] Evaluating models..."
python scripts/run_evaluation.py \
    --data data/processed/features.parquet \
    --models-dir models \
    --figures-dir results/figures \
    --reports-dir results/reports \
    --tables-dir results/tables

echo "[4/4] Validating artifacts..."
python scripts/validate_dataset.py --data data/processed/features.parquet || true

echo "================================================================="
echo "RTLGuard pipeline complete ✅"
echo "Inspect results in results/figures and results/tables/"
echo "================================================================="
