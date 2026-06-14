"""Plain-data representations of parsed Verilog designs.

These dataclasses are backend-agnostic: regardless of whether we used
``pyverilog`` or the regex fallback, the rest of the pipeline consumes
the same shape of object. This keeps the rest of the codebase simple and
testable.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class SignalType(str, Enum):
    WIRE = "wire"
    REG = "reg"
    INPUT = "input"
    OUTPUT = "output"
    INOUT = "inout"
    INTEGER = "integer"
    UNKNOWN = "unknown"


@dataclass
class Port:
    name: str
    direction: str            # "input" | "output" | "inout"
    width: int = 1
    signed: bool = False
    msb: int | None = None
    lsb: int | None = None


@dataclass
class Signal:
    name: str
    sig_type: SignalType = SignalType.WIRE
    width: int = 1
    signed: bool = False
    is_used: bool = True
    is_driven: bool = False
    is_read: bool = False
    line_declared: int | None = None

    @property
    def width_log2(self) -> float:
        import math
        return math.log2(max(self.width, 2))


@dataclass
class Parameter:
    name: str
    value: Any
    width: int = 32


@dataclass
class Instance:
    module_name: str
    instance_name: str
    parameters: dict[str, Any] = field(default_factory=dict)
    port_connections: dict[str, str] = field(default_factory=dict)
    line: int | None = None


@dataclass
class AssignStatement:
    target: str
    expression: str
    line: int | None = None


@dataclass
class AlwaysBlock:
    sensitivity: list[str] = field(default_factory=list)
    body: str = ""
    is_sequential: bool = False
    is_combinational: bool = False
    line: int | None = None


@dataclass
class Module:
    name: str
    ports: list[Port] = field(default_factory=list)
    signals: list[Signal] = field(default_factory=list)
    parameters: list[Parameter] = field(default_factory=list)
    instances: list[Instance] = field(default_factory=list)
    assigns: list[AssignStatement] = field(default_factory=list)
    always_blocks: list[AlwaysBlock] = field(default_factory=list)
    raw_source: str = ""
    file_path: str | None = None
    line_start: int | None = None
    line_end: int | None = None
    extra: dict[str, Any] = field(default_factory=dict)

    # ---- convenience accessors ---------------------------------------
    @property
    def num_ports(self) -> int:
        return len(self.ports)

    @property
    def num_input_ports(self) -> int:
        return sum(1 for p in self.ports if p.direction == "input")

    @property
    def num_output_ports(self) -> int:
        return sum(1 for p in self.ports if p.direction == "output")

    @property
    def num_inout_ports(self) -> int:
        return sum(1 for p in self.ports if p.direction == "inout")

    @property
    def num_signals(self) -> int:
        return len(self.signals)

    @property
    def num_wires(self) -> int:
        return sum(1 for s in self.signals if s.sig_type == SignalType.WIRE)

    @property
    def num_registers(self) -> int:
        return sum(1 for s in self.signals if s.sig_type == SignalType.REG)

    @property
    def num_always_blocks(self) -> int:
        return len(self.always_blocks)

    @property
    def num_assigns(self) -> int:
        return len(self.assigns)

    @property
    def num_instances(self) -> int:
        return len(self.instances)

    @property
    def num_parameters(self) -> int:
        return len(self.parameters)

    @property
    def has_clock(self) -> bool:
        return any("clk" in p.name.lower() for p in self.ports)

    @property
    def has_reset(self) -> bool:
        names = {p.name.lower() for p in self.ports}
        return bool(names & {"rst", "rst_n", "reset", "reset_n", "arst"})


@dataclass
class Design:
    """Top-level container for a parsed Verilog file (may contain multiple modules)."""

    file_path: str
    modules: list[Module] = field(default_factory=list)
    parse_backend: str = "regex"
    parse_warnings: list[str] = field(default_factory=list)
    parse_errors: list[str] = field(default_factory=list)
    source_hash: str = ""
    line_count: int = 0

    @property
    def top_module(self) -> Module | None:
        if not self.modules:
            return None
        # heuristic: largest module is the top
        return max(self.modules, key=lambda m: m.num_signals + m.num_always_blocks * 2)

    def module(self, name: str) -> Module | None:
        for m in self.modules:
            if m.name == name:
                return m
        return None
