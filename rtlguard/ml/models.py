"""Model registry — explicit and discoverable."""

from __future__ import annotations

from typing import Any, Callable

from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier

MODEL_REGISTRY: dict[str, Callable[..., Any]] = {
    "logistic_regression": LogisticRegression,
    "random_forest": RandomForestClassifier,
    "gradient_boosting": GradientBoostingClassifier,
    "mlp": MLPClassifier,
}


def available_models() -> list[str]:
    return sorted(MODEL_REGISTRY.keys())


def build_model(name: str, **params: Any) -> Any:
    if name not in MODEL_REGISTRY:
        raise KeyError(f"Unknown model '{name}'. Available: {available_models()}")
    factory = MODEL_REGISTRY[name]
    merged = {"random_state": 42}
    merged.update(params or {})
    return factory(**merged)
