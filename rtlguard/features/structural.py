"""Structural features: counts of design elements."""

from __future__ import annotations

from rtlguard.parser.design import Design, Module

__all__ = ["structural_features"]


def structural_features(design: Design) -> dict[str, float]:
    """Return a dict of structural features for the top module of ``design``."""
    mod = design.top_module
    if mod is None:
        return {}

    out: dict[str, float] = {
        "num_modules": float(len(design.modules)),
        "num_signals": float(mod.num_signals),
        "num_wires": float(mod.num_wires),
        "num_registers": float(mod.num_registers),
        "num_ports": float(mod.num_ports),
        "num_input_ports": float(mod.num_input_ports),
        "num_output_ports": float(mod.num_output_ports),
        "num_inout_ports": float(mod.num_inout_ports),
        "num_always_blocks": float(mod.num_always_blocks),
        "num_assigns": float(mod.num_assigns),
        "num_instances": float(mod.num_instances),
        "num_parameters": float(mod.num_parameters),
        "num_lines": float(design.line_count),
        "signal_to_port_ratio": _safe_ratio(mod.num_signals, mod.num_ports),
        "register_to_signal_ratio": _safe_ratio(mod.num_registers, mod.num_signals),
        "instance_to_signal_ratio": _safe_ratio(mod.num_instances, mod.num_signals),
    }
    return out


def _safe_ratio(num: int, den: int) -> float:
    return float(num) / float(den) if den else 0.0
