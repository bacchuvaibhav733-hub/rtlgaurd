"""Feature extraction subsystem.

The feature extractor consumes a :class:`Design` and produces a flat
:class:`FeatureVector` suitable for scikit-learn. Features fall into
three categories:

* :mod:`rtlguard.features.structural`  — port/signal/module counts
* :mod:`rtlguard.features.behavioral`  — FSM, always-block, control-flow
* :mod:`rtlguard.features.security_metrics` — rare signals, suspicious
  patterns, X/Z assignments, etc.

All features are deterministic, cheap to compute, and unit-tested.
"""

from rtlguard.features.feature_extractor import (
    FeatureExtractor,
    FeatureVector,
    FEATURE_NAMES,
    NUM_FEATURES,
)

__all__ = ["FeatureExtractor", "FeatureVector", "FEATURE_NAMES", "NUM_FEATURES"]
