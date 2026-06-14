"""Verilog parser subsystem.

The parser is intentionally tolerant: it accepts production Verilog-2005
input and degrades gracefully to a lightweight regex-based frontend when
the full pyverilog toolchain is unavailable. The output is a uniform
:class:`rtlguard.parser.design.Design` object that downstream feature
extractors can consume without caring which backend was used.
"""

from rtlguard.parser.design import (
    Design,
    Module,
    Port,
    Signal,
    AlwaysBlock,
    AssignStatement,
    Instance,
    Parameter,
)
from rtlguard.parser.verilog_parser import parse_file, parse_text, available_backends

__all__ = [
    "Design",
    "Module",
    "Port",
    "Signal",
    "AlwaysBlock",
    "AssignStatement",
    "Instance",
    "Parameter",
    "parse_file",
    "parse_text",
    "available_backends",
]
