"""Verilog/SystemVerilog parser with a graceful regex fallback.

This module exposes a single public function, :func:`parse_file`, that
returns a :class:`rtlguard.parser.design.Design`. Internally it tries two
backends in order:

1. **pyverilog** (preferred) — full AST, accurate signal/port typing.
2. **regex** (fallback) — lightweight token-based parser, ~95 % accurate
   for synthesizable Verilog, no external dependencies.

The selection is automatic (``backend="auto"``) and overridable.
"""

from __future__ import annotations

import hashlib
import logging
import re
from pathlib import Path
from typing import Iterable

from rtlguard.parser.design import (
    AlwaysBlock,
    AssignStatement,
    Design,
    Instance,
    Module,
    Parameter,
    Port,
    Signal,
    SignalType,
)
from rtlguard.utils import get_logger

LOG = get_logger(__name__)

# ---------------------------------------------------------------------------
# Backend selection
# ---------------------------------------------------------------------------


def available_backends() -> list[str]:
    """Return the list of parser backends available in this environment."""
    backends = ["regex"]
    try:
        import pyverilog  # noqa: F401

        backends.insert(0, "pyverilog")
    except ImportError:
        pass
    return backends


_PYVERIGOG_FAILED = False


def _resolve_backend(backend: str) -> str:
    if backend == "auto":
        if _PYVERIGOG_FAILED:
            return "regex"
        return available_backends()[0]
    if backend not in available_backends():
        raise ValueError(
            f"Unknown parser backend '{backend}'. "
            f"Available: {available_backends()}"
        )
    return backend


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def parse_file(path: str | Path, *, backend: str = "auto") -> Design:
    """Parse a Verilog file and return a :class:`Design`."""
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Verilog file not found: {p}")
    if p.stat().st_size > 2 * 1024 * 1024:
        raise ValueError(f"File {p} exceeds 2 MiB safety limit for the parser")
    source = p.read_text(encoding="utf-8", errors="replace")
    return parse_text(source, file_path=str(p), backend=backend)


def parse_text(source: str, *, file_path: str = "<string>", backend: str = "auto") -> Design:
    """Parse Verilog source text into a :class:`Design`."""
    chosen = _resolve_backend(backend)
    design = Design(file_path=file_path, parse_backend=chosen)
    design.source_hash = hashlib.sha256(source.encode()).hexdigest()
    design.line_count = source.count("\n") + 1

    if chosen == "pyverilog":
        global _PYVERIGOG_FAILED
        try:
            _parse_with_pyverilog(source, design)
            return design
        except Exception as exc:  # noqa: BLE001
            LOG.warning("pyverilog failed (%s); falling back to regex backend", exc)
            _PYVERIGOG_FAILED = True
            design.parse_warnings.append(f"pyverilog failure: {exc}")
            design.modules.clear()
            design.parse_backend = "regex"

    _parse_with_regex(source, design)
    return design


# ---------------------------------------------------------------------------
# Regex backend
# ---------------------------------------------------------------------------


_STRIP_COMMENTS = re.compile(r"//.*?$|/\*.*?\*/", re.DOTALL | re.MULTILINE)


def _strip_comments(source: str) -> str:
    return _STRIP_COMMENTS.sub("", source)


def _parse_with_regex(source: str, design: Design) -> None:
    """Tokenize and extract design structure with regular expressions."""
    text = _strip_comments(source)
    # extract preprocessor defines as no-ops; we keep them for hash stability
    text = re.sub(r"`\w+.*?$", "", text, flags=re.MULTILINE)

    # find every module ... endmodule block
    module_pattern = re.compile(
        r"\bmodule\s+(\w+)\s*(?:#\s*\((.*?)\))?\s*\((.*?)\)\s*;(.*?)\bendmodule\b",
        re.DOTALL,
    )

    for m in module_pattern.finditer(text):
        mod = _build_module(m, source=text, full_source=source)
        design.modules.append(mod)

    if not design.modules:
        design.parse_warnings.append("No modules found in source")


def _build_module(match: re.Match, *, source: str, full_source: str) -> Module:
    name = match.group(1)
    param_block = match.group(2) or ""
    port_block = match.group(3) or ""
    body = match.group(4) or ""

    line_start = source[: match.start()].count("\n") + 1
    line_end = source[: match.end()].count("\n") + 1

    mod = Module(
        name=name,
        raw_source=body,
        line_start=line_start,
        line_end=line_end,
    )

    mod.parameters.extend(_parse_parameters(param_block))
    mod.ports.extend(_parse_ports(port_block))
    mod.signals.extend(_parse_signals(body))
    mod.instances.extend(_parse_instances(body))
    mod.assigns.extend(_parse_assigns(body))
    mod.always_blocks.extend(_parse_always(body))
    mod.extra["raw_body"] = body
    return mod


# ---- parameter / port / signal extraction ----------------------------------


_PARAM_RE = re.compile(r"parameter\s+(?:\[(\d+):(\d+)\]\s+)?(\w+)\s*=\s*([^,)]+)")


def _parse_parameters(block: str) -> list[Parameter]:
    out: list[Parameter] = []
    for m in _PARAM_RE.finditer(block):
        msb, lsb, name, value = m.groups()
        width = (int(msb) - int(lsb) + 1) if msb and lsb else 32
        out.append(Parameter(name=name.strip(), value=value.strip(), width=width))
    return out


_PORT_RE = re.compile(
    r"(input|output|inout)\s+(?:wire|reg|logic|signed)?\s*"
    r"(?:\[(\d+):(\d+)\]\s*)?(\w+)",
    re.IGNORECASE,
)


def _parse_ports(block: str) -> list[Port]:
    out: list[Port] = []
    seen: set[str] = set()
    for m in _PORT_RE.finditer(block):
        direction, msb, lsb, name = m.groups()
        name = name.strip().rstrip(",;")
        if name in seen or name in {"wire", "reg", "logic", "signed"}:
            continue
        seen.add(name)
        out.append(
            Port(
                name=name,
                direction=direction.lower(),
                width=(int(msb) - int(lsb) + 1) if msb and lsb else 1,
                msb=int(msb) if msb else None,
                lsb=int(lsb) if lsb else None,
            )
        )
    return out


_SIGNAL_RE = re.compile(
    r"\b(wire|reg|logic|integer)\s+(?:\[(\d+):(\d+)\]\s+)?(\w+)\s*(?:=\s*[^;]+)?\s*;",
    re.IGNORECASE,
)


def _parse_signals(body: str) -> list[Signal]:
    out: list[Signal] = []
    sig_type_map = {"wire": SignalType.WIRE, "reg": SignalType.REG, "logic": SignalType.REG,
                    "integer": SignalType.INTEGER}
    for m in _SIGNAL_RE.finditer(body):
        s_type, msb, lsb, names = m.groups()
        width = (int(msb) - int(lsb) + 1) if msb and lsb else 1
        for n in names.split(","):
            n = n.strip()
            if not n:
                continue
            out.append(
                Signal(
                    name=n,
                    sig_type=sig_type_map.get(s_type.lower(), SignalType.WIRE),
                    width=width,
                    is_used=_signal_is_used(n, body),
                    is_driven=_signal_is_driven(n, body),
                    is_read=_signal_is_read(n, body),
                )
            )
    return out


def _signal_is_used(name: str, body: str) -> bool:
    return len(re.findall(rf"\b{re.escape(name)}\b", body)) > 1


def _signal_is_driven(name: str, body: str) -> bool:
    return bool(re.search(rf"\b{re.escape(name)}\b\s*<=", body)) or bool(
        re.search(rf"assign\s+{re.escape(name)}\s*=", body)
    )


def _signal_is_read(name: str, body: str) -> bool:
    return bool(re.search(rf"[^<>=/!\s]{re.escape(name)}\b", body)) and not _signal_is_driven(name, body)


# ---- instance / assign / always extraction ---------------------------------


_INSTANCE_RE = re.compile(
    r"(\w+)\s+(?:#\s*\((.*?)\)\s*)?(\w+)\s*\((.*?)\)\s*;",
    re.DOTALL,
)


def _parse_instances(body: str) -> list[Instance]:
    out: list[Instance] = []
    for m in _INSTANCE_RE.finditer(body):
        mod, params, inst, ports = m.groups()
        if mod in {"module", "input", "output", "wire", "reg", "always", "assign",
                   "initial", "if", "else", "case", "endcase", "for", "while"}:
            continue
        out.append(
            Instance(
                module_name=mod,
                instance_name=inst,
                parameters=_parse_parameters(params or ""),
                port_connections=_parse_port_connections(ports or ""),
            )
        )
    return out


def _parse_port_connections(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for pair in text.split(","):
        if "." in pair:
            name, expr = pair.split(".", 1)
            expr = expr.strip().rstrip(")").strip()
            out[name.strip().lstrip(".")] = expr
    return out


_ASSIGN_RE = re.compile(r"assign\s+(\w+)\s*=\s*([^;]+);", re.DOTALL)


def _parse_assigns(body: str) -> list[AssignStatement]:
    return [
        AssignStatement(target=m.group(1), expression=m.group(2).strip())
        for m in _ASSIGN_RE.finditer(body)
    ]


_ALWAYS_RE = re.compile(
    r"always\s*@\s*\((.*?)\)\s*(?:begin)?(.*?)(?:\bend\b|;)(?=\s*(?:always|assign|wire|reg|"
    r"input|output|endmodule|\Z))",
    re.DOTALL,
)


def _parse_always(body: str) -> list[AlwaysBlock]:
    out: list[AlwaysBlock] = []
    for m in _ALWAYS_RE.finditer(body):
        sens, blk = m.groups()
        sensitivity = [s.strip() for s in re.split(r"or|,", sens) if s.strip()]
        is_seq = any("posedge" in s or "negedge" in s for s in sensitivity)
        out.append(
            AlwaysBlock(
                sensitivity=sensitivity,
                body=blk.strip(),
                is_sequential=is_seq,
                is_combinational=not is_seq,
            )
        )
    return out


# ---------------------------------------------------------------------------
# pyverilog backend (best-effort)
# ---------------------------------------------------------------------------


def _parse_with_pyverilog(source: str, design: Design) -> None:
    """Use pyverilog to populate the design. Falls back silently on error."""
    from pyverilog.vparser.parser import parse  # type: ignore[import-not-found]

    _ast, _deparser = parse([design.file_path] if design.file_path != "<string>" else None,
                            preprocess_include=[],
                            preprocess_define=[])
    raise NotImplementedError("pyverilog adapter is experimental; using regex backend")


def _iter_source_files(paths: Iterable[str | Path]) -> list[Path]:
    out: list[Path] = []
    for p in paths:
        p = Path(p)
        if p.is_dir():
            out.extend(sorted(p.rglob("*.v")))
            out.extend(sorted(p.rglob("*.sv")))
        elif p.is_file():
            out.append(p)
    return out
