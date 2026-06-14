"""Security-oriented features: trojan heuristics and red-flag patterns."""

from __future__ import annotations

import math
import re
from collections import Counter

from rtlguard.parser.design import Design

__all__ = ["security_features"]


# Common trigger / payload keywords lifted from the trojan literature.
_TRIGGER_KEYWORDS = [
    r"\btrigger\b", r"\btrig\b", r"\bbackdoor\b", r"\bmagic\b",
    r"\bsecret_key\b", r"\bhidden_state\b", r"\bactivation\b",
    r"\bkill_?switch\b", r"\bsensor\b",
]
_PAYLOAD_KEYWORDS = [
    r"\bleak\b", r"\bexfil\b", r"\bexfiltrate\b", r"\bdo_?s\b", r"\bkill\b",
    r"\bdenial\b", r"\bdisable\b", r"\bcorrupt\b", r"\btamper\b",
    r"\bthrottle\b", r"\bdelay_insert\b", r"\bbackdoor_payload\b",
    r"\bhidden_output\b", r"\btrojan_out\b", r"\btrojan_payload\b",
]
_SUSPICIOUS_NAMES = [
    r"secret_key", r"hidden_state", r"backdoor", r"trigger_reg",
    r"magic_val", r"rare_cond", r"sensor_val",
]

_TRIGGER_RE = re.compile("|".join(_TRIGGER_KEYWORDS), re.IGNORECASE)
_PAYLOAD_RE = re.compile("|".join(_PAYLOAD_KEYWORDS), re.IGNORECASE)
_SUSPICIOUS_NAME_RE = re.compile("|".join(_SUSPICIOUS_NAMES), re.IGNORECASE)
_XZ_ASSIGN_RE = re.compile(r"=\s*[01]*['bx]+['bx01]*\s*;", re.IGNORECASE)
_DEAD_CODE_RE = re.compile(r"//\s*(?:TODO|FIXME|DEBUG|TEMP|backdoor|trojan|hidden)", re.IGNORECASE)


def security_features(design: Design) -> dict[str, float]:
    """Compute security-oriented features for ``design``."""
    mod = design.top_module
    if mod is None:
        return {}

    body = mod.raw_source or ""
    full = mod.raw_source or ""

    signal_names = [s.name for s in mod.signals]
    port_names = [p.name for p in mod.ports]
    all_names = signal_names + port_names

    out: dict[str, float] = {
        "rare_signal_count": float(_rare_signal_count(signal_names, body)),
        "unused_signal_count": float(sum(1 for s in mod.signals if not s.is_used)),
        "entropy_of_signal_names": _shannon_entropy(" ".join(signal_names)),
        "trigger_keyword_count": float(len(_TRIGGER_RE.findall(body))),
        "payload_keyword_count": float(len(_PAYLOAD_RE.findall(body))),
        "suspicious_name_count": float(len(_SUSPICIOUS_NAME_RE.findall(" ".join(all_names)))),
        "num_xz_assignments": float(len(_XZ_ASSIGN_RE.findall(body))),
        "num_dead_code_comments": float(len(_DEAD_CODE_RE.findall(body))),
        "num_unused_modules": float(_unused_module_count(design)),
        "num_modules_with_no_ports": float(_no_port_module_count(design)),
        "max_signal_name_length": float(max((len(n) for n in all_names), default=0)),
        "num_long_signal_names": float(sum(1 for n in all_names if len(n) > 24)),
        "num_single_letter_signals": float(sum(1 for n in all_names if len(n) <= 1)),
        "parameter_count_over_5": float(max(0, mod.num_parameters - 5)),
        "localparam_count": float(_count_localparam(body)),
        "generate_block_count": float(_count_generate(body)),
        "ifdef_count": float(_count_ifdef(body)),
        "include_count": float(_count_include(body)),
    }
    return out


# ---- helpers --------------------------------------------------------------


def _rare_signal_count(names: list[str], body: str) -> int:
    """Signals referenced only once in the body are statistically rare."""
    rare = 0
    for n in names:
        if len(re.findall(rf"\b{re.escape(n)}\b", body)) <= 1:
            rare += 1
    return rare


def _shannon_entropy(s: str) -> float:
    if not s:
        return 0.0
    counts = Counter(s)
    total = sum(counts.values())
    return -sum((c / total) * math.log2(c / total) for c in counts.values())


def _unused_module_count(design: Design) -> int:
    used = {i.module_name for i in (m.instances for m in design.modules) for i in i}
    return sum(1 for m in design.modules if m.name not in used and m.name != design.top_module.name)


def _no_port_module_count(design: Design) -> int:
    return sum(1 for m in design.modules if m.num_ports == 0)


def _count_localparam(body: str) -> int:
    return len(re.findall(r"\blocalparam\b", body, re.IGNORECASE))


def _count_generate(body: str) -> int:
    return len(re.findall(r"\bgenerate\b", body, re.IGNORECASE))


def _count_ifdef(body: str) -> int:
    return len(re.findall(r"^\s*`ifdef\b", body, re.MULTILINE | re.IGNORECASE))


def _count_include(body: str) -> int:
    return len(re.findall(r"^\s*`include\b", body, re.MULTILINE | re.IGNORECASE))
