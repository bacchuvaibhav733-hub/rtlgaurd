"""Inference: load a trained model and score a new feature vector."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

import joblib
import numpy as np

from rtlguard.features import FeatureExtractor, FeatureVector
from rtlguard.utils import get_logger

LOG = get_logger(__name__)


def score(features: FeatureVector, *, model_path: str) -> dict:
    """Score a single :class:`FeatureVector` with a trained model.

    Returns a dict ``{"label": int, "probability": float, "verdict": str}``.
    """
    model = joblib.load(model_path)
    X = features.as_array().reshape(1, -1)
    label = int(model.predict(X)[0])
    proba = float(model.predict_proba(X)[0, 1]) if hasattr(model, "predict_proba") else float(label)
    return {
        "label": label,
        "probability": proba,
        "verdict": "trojan" if label == 1 else "benign",
        "confidence": max(proba, 1.0 - proba),
    }


def score_batch(
    features: Iterable[FeatureVector], *, model_path: str
) -> list[dict]:
    model = joblib.load(model_path)
    X = np.vstack([f.as_array() for f in features])
    preds = model.predict(X)
    probas = (
        model.predict_proba(X)[:, 1] if hasattr(model, "predict_proba") else preds
    )
    return [
        {
            "label": int(p),
            "probability": float(pr),
            "verdict": "trojan" if int(p) == 1 else "benign",
            "confidence": float(max(pr, 1.0 - pr)),
        }
        for p, pr in zip(preds, probas)
    ]
