"""Behavioral features: FSM, control flow, sequential logic."""

from __future__ import annotations

import re

from rtlguard.parser.design import Design, Module

__all__ = ["behavioral_features"]


_FSM_RE = re.compile(r"\b(?:state|state_reg|curr_state|next_state|fsm_state)\b", re.IGNORECASE)
_CASE_RE = re.compile(r"\bcase\s*\(", re.IGNORECASE)
_IF_RE = re.compile(r"\bif\s*\(", re.IGNORECASE)
_FOR_RE = re.compile(r"\bfor\s*\(", re.IGNORECASE)
_WHILE_RE = re.compile(r"\bwhile\s*\(", re.IGNORECASE)
_BEGIN_END_DEPTH_RE = re.compile(r"\b(begin|end|case|endcase)\b", re.IGNORECASE)


def behavioral_features(design: Design) -> dict[str, float]:
    """Compute behavioral features for ``design``'s top module."""
    mod = design.top_module
    if mod is None:
        return {}

    body = mod.raw_source or ""

    out: dict[str, float] = {
        "has_clock": float(bool(mod.has_clock)),
        "has_reset": float(bool(mod.has_reset)),
        "num_fsm_signals": float(len(_FSM_RE.findall(body))),
        "num_case_statements": float(len(_CASE_RE.findall(body))),
        "num_if_statements": float(len(_IF_RE.findall(body))),
        "num_for_loops": float(len(_FOR_RE.findall(body))),
        "num_while_loops": float(len(_WHILE_RE.findall(body))),
        "num_sequential_always": float(sum(1 for a in mod.always_blocks if a.is_sequential)),
        "num_combinational_always": float(sum(1 for a in mod.always_blocks if a.is_combinational)),
        "max_nesting_depth": _max_nesting(body),
        "case_to_if_ratio": _safe_ratio(len(_CASE_RE.findall(body)),
                                        len(_IF_RE.findall(body))),
        "sequential_to_total_always": _safe_ratio(
            sum(1 for a in mod.always_blocks if a.is_sequential),
            mod.num_always_blocks,
        ),
    }
    return out


def _max_nesting(body: str) -> float:
    depth = 0
    max_depth = 0
    for tok in _BEGIN_END_DEPTH_RE.findall(body):
        if tok.lower() in {"begin", "case"}:
            depth += 1
            max_depth = max(max_depth, depth)
        else:
            depth = max(depth - 1, 0)
    return float(max_depth)


def _safe_ratio(num: int, den: int) -> float:
    return float(num) / float(den) if den else 0.0
