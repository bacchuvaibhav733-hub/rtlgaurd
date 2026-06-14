"""Model training with cross-validation and persistence."""

from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

import joblib
import numpy as np
from sklearn.model_selection import StratifiedKFold, train_test_split

from rtlguard.ml.dataset import Dataset
from rtlguard.ml.models import build_model
from rtlguard.utils.io import ensure_dir, write_json
from rtlguard.utils import get_logger

LOG = get_logger(__name__)


@dataclass
class TrainConfig:
    model_name: str = "random_forest"
    model_params: dict = field(default_factory=dict)
    test_size: float = 0.2
    validation_size: float = 0.1
    n_folds: int = 5
    seed: int = 42
    out_dir: str = "models"


@dataclass
class TrainResult:
    model_name: str
    cv_scores: dict
    test_metrics: dict
    train_time_s: float
    model_path: str
    feature_names: list[str]


class Trainer:
    """Train, cross-validate, and persist a classifier."""

    def __init__(self, config: TrainConfig | None = None) -> None:
        self.config = config or TrainConfig()

    def run(self, dataset: Dataset) -> TrainResult:
        cfg = self.config
        LOG.info("Training model '%s' on %d samples", cfg.model_name, dataset.n_samples)

        # ---- split -----------------------------------------------------
        X_train, X_test, y_train, y_test = train_test_split(
            dataset.X,
            dataset.y,
            test_size=cfg.test_size,
            random_state=cfg.seed,
            stratify=dataset.y,
        )

        # ---- model -----------------------------------------------------
        model = build_model(cfg.model_name, **cfg.model_params)

        # ---- cross validation -----------------------------------------
        cv = StratifiedKFold(n_splits=cfg.n_folds, shuffle=True, random_state=cfg.seed)
        cv_scores = _cross_validate(model, X_train, y_train, cv)

        # ---- final fit -------------------------------------------------
        t0 = time.perf_counter()
        model.fit(X_train, y_train)
        train_time = time.perf_counter() - t0

        # ---- test metrics ---------------------------------------------
        from sklearn.metrics import (
            accuracy_score,
            f1_score,
            precision_score,
            recall_score,
            roc_auc_score,
        )
        y_pred = model.predict(X_test)
        y_proba = model.predict_proba(X_test)[:, 1] if hasattr(model, "predict_proba") else y_pred
        test_metrics = {
            "accuracy": float(accuracy_score(y_test, y_pred)),
            "precision": float(precision_score(y_test, y_pred, zero_division=0)),
            "recall": float(recall_score(y_test, y_pred, zero_division=0)),
            "f1": float(f1_score(y_test, y_pred, zero_division=0)),
            "roc_auc": float(roc_auc_score(y_test, y_proba)) if y_proba is not None else float("nan"),
        }

        # ---- persist ---------------------------------------------------
        out = ensure_dir(cfg.out_dir)
        model_path = out / f"{cfg.model_name}.joblib"
        joblib.dump(model, model_path)

        result = TrainResult(
            model_name=cfg.model_name,
            cv_scores=cv_scores,
            test_metrics=test_metrics,
            train_time_s=float(train_time),
            model_path=str(model_path),
            feature_names=dataset.feature_names,
        )
        write_json(asdict(result), out / f"{cfg.model_name}.report.json")
        LOG.info("Model saved to %s", model_path)
        return result


def _cross_validate(model, X, y, cv) -> dict:
    from sklearn.metrics import f1_score, roc_auc_score

    fold_metrics = {"f1": [], "roc_auc": [], "accuracy": []}
    from sklearn.metrics import accuracy_score

    for tr_idx, va_idx in cv.split(X, y):
        clone = _safe_clone(model)
        clone.fit(X[tr_idx], y[tr_idx])
        y_pred = clone.predict(X[va_idx])
        y_proba = clone.predict_proba(X[va_idx])[:, 1] if hasattr(clone, "predict_proba") else y_pred
        fold_metrics["accuracy"].append(float(accuracy_score(y[va_idx], y_pred)))
        fold_metrics["f1"].append(float(f1_score(y[va_idx], y_pred, zero_division=0)))
        if y_proba is not None and len(np.unique(y[va_idx])) > 1:
            fold_metrics["roc_auc"].append(float(roc_auc_score(y[va_idx], y_proba)))
    return {k: {"mean": float(np.mean(v)), "std": float(np.std(v)), "folds": v} for k, v in fold_metrics.items()}


def _safe_clone(model):
    from sklearn.base import clone

    return clone(model)
