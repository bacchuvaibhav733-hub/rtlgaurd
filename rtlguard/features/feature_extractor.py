"""Combined feature extractor — produces a flat :class:`FeatureVector`."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from rtlguard.features import behavioral, security_metrics, structural
from rtlguard.parser.design import Design
from rtlguard.utils import get_logger

LOG = get_logger(__name__)


@dataclass
class FeatureVector:
    """Flat, ordered feature vector for a single design."""

    values: list[float]
    names: list[str]
    source_hash: str = ""
    label: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if len(self.values) != len(self.names):
            raise ValueError(
                f"FeatureVector length mismatch: {len(self.values)} values "
                f"vs {len(self.names)} names"
            )

    def as_array(self) -> np.ndarray:
        return np.asarray(self.values, dtype=np.float64)

    def as_dict(self) -> dict[str, float]:
        return dict(zip(self.names, self.values))


def _collect_feature_names() -> list[str]:
    sample_design = _dummy_design()
    feats: dict[str, float] = {}
    feats.update(structural.structural_features(sample_design))
    feats.update(behavioral.behavioral_features(sample_design))
    feats.update(security_metrics.security_features(sample_design))
    # stable ordering
    return sorted(feats.keys())


def _dummy_design() -> Design:
    """Build a tiny in-memory design so we can derive the feature schema."""
    from rtlguard.parser.design import (
        AlwaysBlock,
        AssignStatement,
        Instance,
        Module,
        Port,
        Signal,
        SignalType,
    )

    sig = Signal(name="clk", sig_type=SignalType.WIRE)
    port = Port(name="clk", direction="input")
    inst = Instance(module_name="sub", instance_name="u_sub")
    assign = AssignStatement(target="y", expression="a & b")
    always = AlwaysBlock(sensitivity=["posedge clk"], body="", is_sequential=True)
    m = Module(name="dummy", ports=[port], signals=[sig],
               instances=[inst], assigns=[assign], always_blocks=[always],
               raw_source="// dummy")
    return Design(file_path="<dummy>", modules=[m])


FEATURE_NAMES: list[str] = _collect_feature_names()
NUM_FEATURES: int = len(FEATURE_NAMES)


class FeatureExtractor:
    """Stateless feature extractor."""

    def __init__(self, *, feature_names: list[str] | None = None) -> None:
        self.feature_names: list[str] = feature_names or FEATURE_NAMES

    def extract(self, design: Design) -> FeatureVector:
        feats: dict[str, float] = {}
        feats.update(structural.structural_features(design))
        feats.update(behavioral.behavioral_features(design))
        feats.update(security_metrics.security_features(design))

        # fill in any missing features (e.g. top module missing)
        for n in self.feature_names:
            feats.setdefault(n, 0.0)

        # enforce a consistent ordering
        ordered = [feats[n] for n in self.feature_names]
        return FeatureVector(
            values=ordered,
            names=list(self.feature_names),
            source_hash=design.source_hash,
            metadata={"file_path": design.file_path, "backend": design.parse_backend},
        )

    def fingerprint(self, design: Design) -> str:
        """Stable, content-based fingerprint for a design's feature set."""
        fv = self.extract(design)
        payload = "|".join(f"{n}={v:.6f}" for n, v in zip(fv.names, fv.values))
        return hashlib.sha256(payload.encode()).hexdigest()
