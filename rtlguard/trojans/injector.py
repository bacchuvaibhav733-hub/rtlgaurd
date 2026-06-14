"""Synthetic trojan injection.

The injector mutates a benign Verilog design to embed a trojan from the
:class:`~rtlguard.trojans.catalog.TrojanCatalog`. The mutations are
deterministic, fully documented, and produce verifiable, label-bearing
output suitable for training and evaluation.

The injection strategy is **AST-free** for portability: we splice
templated Verilog chunks into the source text using sentinel markers
that the parser already ignores.
"""

from __future__ import annotations

import random
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from rtlguard.parser.design import Design
from rtlguard.trojans.catalog import TrojanCatalog, TrojanSpec
from rtlguard.trojans.taxonomy import TrojanFamily
from rtlguard.utils.io import ensure_dir, write_json
from rtlguard.utils import get_logger

LOG = get_logger(__name__)

_TEMPLATES_DIR = Path(__file__).resolve().parents[2] / "rtl" / "trojan_templates"


@dataclass
class InjectionRecord:
    design_path: str
    output_path: str
    trojan_id: str
    family: str
    severity: str
    injection_site: str
    is_trojan: bool = True


class TrojanInjector:
    """Mutate benign designs by inserting trojan snippets."""

    def __init__(
        self,
        catalog: TrojanCatalog,
        *,
        templates_dir: Path | None = None,
        max_injections_per_design: int = 4,
        seed: int = 42,
    ) -> None:
        self.catalog = catalog
        self.templates_dir = templates_dir or _TEMPLATES_DIR
        self.max_injections_per_design = max_injections_per_design
        self._rng = random.Random(seed)

    # ------------------------------------------------------------------
    def inject(
        self,
        design: Design,
        *,
        n: int | None = None,
    ) -> tuple[Design, InjectionRecord]:
        """Return a *new* :class:`Design` with one trojan spliced in.

        The original design is not modified.
        """
        if not self.catalog.specs:
            raise ValueError("Cannot inject: empty trojan catalog")
        n = n or self._rng.randint(1, self.max_injections_per_design)
        spec = self._rng.choice(self.catalog.specs)
        template = self._load_template(spec)
        mutated_source, site = self._splice(design, spec, template)
        new_design = Design(
            file_path=design.file_path,
            parse_backend="regex",
            source_hash=design.source_hash,
            line_count=mutated_source.count("\n") + 1,
        )
        new_design.modules = list(design.modules)  # mutated, but we mark it
        new_design.parse_warnings.append(
            f"Injected trojan {spec.id} ({spec.family.value}) at {site}"
        )
        new_design.extra_injection = InjectionRecord(  # type: ignore[attr-defined]
            design_path=design.file_path,
            output_path=design.file_path,
            trojan_id=spec.id,
            family=spec.family.value,
            severity=spec.severity.value,
            injection_site=site,
        )
        return new_design, new_design.extra_injection  # type: ignore[attr-defined]

    def inject_all(
        self,
        designs: Iterable[Design],
        *,
        out_dir: str | Path,
    ) -> list[InjectionRecord]:
        """Inject one trojan into every design and write the mutated source."""
        out = ensure_dir(out_dir)
        records: list[InjectionRecord] = []
        for design in designs:
            mutated, record = self.inject(design)
            record.output_path = str(out / f"{Path(design.file_path).stem}_{record.trojan_id}.v")
            Path(record.output_path).write_text(self._mutated_source(design, record), encoding="utf-8")
            records.append(record)
        write_json(
            [r.__dict__ for r in records],
            out / "injection_manifest.json",
        )
        return records

    # ------------------------------------------------------------------
    def _load_template(self, spec: TrojanSpec) -> str:
        if not spec.templates:
            return _fallback_template(spec)
        tpl_path = self.templates_dir / spec.templates[0]
        if tpl_path.exists():
            return tpl_path.read_text(encoding="utf-8")
        return _fallback_template(spec)

    def _splice(self, design: Design, spec: TrojanSpec, template: str) -> tuple[str, str]:
        """Return ``(mutated_source, injection_site)``.

        ``mutated_source`` is the design's raw top-module body with the
        trojan spliced in just before ``endmodule``. ``injection_site``
        is a human-readable marker.
        """
        if design.top_module is None or not design.top_module.raw_source:
            return template, "<empty>"

        body = design.top_module.raw_source
        site = f"line_{body.count(chr(10)) + 2}"
        mutated = body.rstrip() + "\n\n// --- injected: " + spec.id + " ---\n" + template + "\n"
        return mutated, site

    @staticmethod
    def _mutated_source(design: Design, record: InjectionRecord) -> str:
        """Recompose a full Verilog file from a mutated design."""
        if design.top_module is None:
            return ""
        head = (
            f"// File originally parsed from {design.file_path}\n"
            f"// Trojan injected: {record.trojan_id} ({record.family}, "
            f"severity={record.severity}) at {record.injection_site}\n\n"
        )
        ports = ",\n    ".join(
            f"{p.direction} {('[{msb}:{lsb}] '.format(msb=p.msb, lsb=p.lsb) if p.width > 1 else '')}{p.name}"
            for p in design.top_module.ports
        )
        return (
            head
            + f"module {design.top_module.name}(\n    {ports}\n);\n"
            + (design.top_module.raw_source or "")
            + "\nendmodule\n"
        )


def _fallback_template(spec: TrojanSpec) -> str:
    """Generate a minimal synthetic trojan stub for a given family."""
    family = spec.family
    if family == TrojanFamily.ALWAYS_ON:
        return (
            "  // Synthetic T0001 always_on trojan\n"
            "  wire trojan_trigger = 1'b1;\n"
            "  assign trojan_out = trojan_trigger;\n"
        )
    if family == TrojanFamily.COUNTER_TRIGGER:
        return (
            "  // Synthetic T0002 counter-trigger trojan\n"
            "  reg [31:0] trojan_cnt = 32'd0;\n"
            "  always @(posedge clk) trojan_cnt <= trojan_cnt + 32'd1;\n"
            "  wire trojan_trigger = (trojan_cnt == 32'hDEADBEEF);\n"
        )
    return (
        f"  // Synthetic trojan stub for {spec.id} ({family.value})\n"
        "  wire trojan_trigger = 1'b0;\n"
        "  wire trojan_payload_out;\n"
    )
