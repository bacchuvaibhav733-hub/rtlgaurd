"""Trojan catalog loader.

The catalog is the single source of truth for trojan families used in
training and evaluation. It is loaded from YAML and exposed as dataclass
records for type safety.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

from rtlguard.trojans.taxonomy import Severity, TrojanFamily


@dataclass
class TrojanSpec:
    id: str
    family: TrojanFamily
    trigger: str
    payload: str
    severity: Severity
    reference: str
    templates: list[str] = field(default_factory=list)
    detectable_signals: list[str] = field(default_factory=list)


class TrojanCatalog:
    """A read-only catalog of trojan specifications."""

    def __init__(self, specs: list[TrojanSpec]) -> None:
        self._specs = list(specs)
        self._by_id = {s.id: s for s in self._specs}

    # ------------------------------------------------------------------
    @classmethod
    def from_yaml(cls, path: str | Path) -> "TrojanCatalog":
        path = Path(path)
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        raw = data.get("trojans", [])
        specs: list[TrojanSpec] = []
        for entry in raw:
            specs.append(
                TrojanSpec(
                    id=entry["id"],
                    family=TrojanFamily(entry["family"]),
                    trigger=entry.get("trigger", ""),
                    payload=entry.get("payload", ""),
                    severity=Severity(entry.get("severity", "medium")),
                    reference=entry.get("reference", ""),
                    templates=entry.get("templates", []),
                    detectable_signals=entry.get("detectable_signals", []),
                )
            )
        return cls(specs)

    # ------------------------------------------------------------------
    @property
    def specs(self) -> list[TrojanSpec]:
        return list(self._specs)

    def __iter__(self):
        return iter(self._specs)

    def __len__(self) -> int:
        return len(self._specs)

    def by_id(self, trojan_id: str) -> TrojanSpec | None:
        return self._by_id.get(trojan_id)

    def by_family(self, family: TrojanFamily) -> list[TrojanSpec]:
        return [s for s in self._specs if s.family == family]

    def summary_table(self) -> str:
        lines = ["| ID | Family | Severity | Reference |", "|---|---|---|---|"]
        for s in self._specs:
            lines.append(f"| {s.id} | {s.family.value} | {s.severity.value} | {s.reference} |")
        return "\n".join(lines)
