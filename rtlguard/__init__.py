"""RTLGuard — AI-assisted hardware trojan detection for open-source Verilog.

This package implements a four-stage pipeline:

1. Parse :class:`VerilogDesign` files into AST and dataflow graphs.
2. Extract :class:`FeatureVector` objects from parsed designs.
3. Train and evaluate ML :class:`Classifier` models.
4. Generate human-readable reports from predictions.

Top-level convenience entrypoints
---------------------------------

>>> from rtlguard import parse_design, extract_features, score_design
>>> design = parse_design("aes_top.v")
>>> feats = extract_features(design)
>>> proba = score_design(feats, model_path="models/random_forest.joblib")
"""

from __future__ import annotations

from importlib import metadata as _metadata

try:
    __version__ = _metadata.version("rtlguard")
except _metadata.PackageNotFoundError:  # pragma: no cover - dev install
    __version__ = "0.1.0"

__author__ = "RTLGuard Contributors"
__license__ = "MIT"
__all__ = [
    "__version__",
    "parse_design",
    "extract_features",
    "score_design",
]


def parse_design(path, *, backend: str = "auto"):
    """Parse a Verilog/SystemVerilog file and return a :class:`Design`."""
    from rtlguard.parser.verilog_parser import parse_file

    return parse_file(path, backend=backend)


def extract_features(design):
    """Compute the canonical feature vector for a parsed design."""
    from rtlguard.features.feature_extractor import FeatureExtractor

    return FeatureExtractor().extract(design)


def score_design(features, *, model_path: str):
    """Score a feature vector with a trained model and return trojan probability."""
    from rtlguard.ml.inference import score

    return score(features, model_path=model_path)
