"""Dataset construction and persistence.

The :class:`Dataset` is a thin wrapper around an ``(X, y)`` pair plus
metadata. We deliberately avoid the heavy ``torch`` / ``tf`` abstractions
to keep the dependency surface small.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd

from rtlguard.features import FeatureExtractor, FeatureVector
from rtlguard.parser.design import Design
from rtlguard.utils.io import ensure_dir, file_sha256, write_json
from rtlguard.utils import get_logger

LOG = get_logger(__name__)


@dataclass
class Dataset:
    X: np.ndarray
    y: np.ndarray
    feature_names: list[str]
    metadata: list[dict] = field(default_factory=list)
    label_map: dict[str, int] = field(default_factory=lambda: {"benign": 0, "trojan": 1})

    # ------------------------------------------------------------------
    @property
    def n_samples(self) -> int:
        return int(self.X.shape[0])

    @property
    def n_features(self) -> int:
        return int(self.X.shape[1])

    @property
    def class_balance(self) -> dict[str, float]:
        unique, counts = np.unique(self.y, return_counts=True)
        total = counts.sum()
        return {int(k): float(c) / total for k, c in zip(unique, counts)}

    # ------------------------------------------------------------------
    def to_parquet(self, path: str | Path) -> Path:
        ensure_dir(Path(path).parent)
        df = pd.DataFrame(self.X, columns=self.feature_names)
        df["__label__"] = self.y
        df["__source_hash__"] = [m.get("source_hash", "") for m in self.metadata]
        df["__file_path__"] = [m.get("file_path", "") for m in self.metadata]
        df.to_parquet(path, index=False)
        # sidecar metadata
        write_json(
            {
                "n_samples": self.n_samples,
                "n_features": self.n_features,
                "feature_names": self.feature_names,
                "label_map": self.label_map,
                "class_balance": self.class_balance,
                "source_hash": self.fingerprint(),
            },
            Path(path).with_suffix(".meta.json"),
        )
        LOG.info("Wrote dataset (%d samples, %d features) to %s", self.n_samples, self.n_features, path)
        return Path(path)

    @classmethod
    def from_parquet(cls, path: str | Path) -> "Dataset":
        df = pd.read_parquet(path)
        feature_names = [c for c in df.columns if not c.startswith("__")]
        meta_cols = [c for c in df.columns if c.startswith("__")]
        meta = df[meta_cols].to_dict(orient="records")
        return cls(
            X=df[feature_names].to_numpy(dtype=np.float64),
            y=df["__label__"].to_numpy(dtype=np.int64),
            feature_names=feature_names,
            metadata=meta,
        )

    def fingerprint(self) -> str:
        h = hashlib.sha256()
        h.update(self.X.tobytes())
        h.update(self.y.tobytes())
        h.update(json.dumps(self.feature_names, sort_keys=True).encode())
        return h.hexdigest()


# ---------------------------------------------------------------------------
# Builder
# ---------------------------------------------------------------------------


def build_dataset_from_designs(
    designs_with_labels: Iterable[tuple[Design, int]],
    *,
    extractor: FeatureExtractor | None = None,
) -> Dataset:
    """Extract features and stack them into a :class:`Dataset`.

    ``designs_with_labels`` is an iterable of ``(Design, label)`` pairs.
    """
    extractor = extractor or FeatureExtractor()
    rows: list[FeatureVector] = []
    labels: list[int] = []
    meta: list[dict] = []

    for design, label in designs_with_labels:
        try:
            fv = extractor.extract(design)
        except Exception as exc:  # noqa: BLE001
            LOG.warning("Feature extraction failed for %s: %s", design.file_path, exc)
            continue
        rows.append(fv)
        labels.append(label)
        meta.append(
            {
                "file_path": design.file_path,
                "source_hash": fv.source_hash,
                "label": label,
            }
        )

    if not rows:
        raise ValueError("No designs could be feature-extracted; dataset is empty")

    X = np.vstack([r.as_array() for r in rows])
    y = np.asarray(labels, dtype=np.int64)
    return Dataset(X=X, y=y, feature_names=list(rows[0].names), metadata=meta)
