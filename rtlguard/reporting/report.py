"""Markdown / JSON / SARIF report rendering."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import jinja2

from rtlguard.utils.io import ensure_dir
from rtlguard.utils import get_logger

LOG = get_logger(__name__)


_TPL_DIR = Path(__file__).resolve().parent / "templates"
_JINJA = jinja2.Environment(
    loader=jinja2.FileSystemLoader(str(_TPL_DIR)),
    autoescape=False,
    trim_blocks=True,
    lstrip_blocks=True,
)


@dataclass
class Finding:
    file_path: str
    verdict: str
    probability: float
    confidence: float
    explanation: list[str] = field(default_factory=list)
    top_features: list[tuple[str, float]] = field(default_factory=list)
    rule_id: str = "RTLGUARD-TROJAN"


@dataclass
class ReportBuilder:
    findings: list[Finding] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def add(self, finding: Finding) -> None:
        self.findings.append(finding)

    # ------------------------------------------------------------------
    def to_markdown(self) -> str:
        meta = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "rtlguard_version": "0.1.0",
            **self.metadata,
        }
        tpl = _JINJA.get_template("report.md.j2")
        return tpl.render(meta=meta, findings=self.findings)

    def to_json(self) -> str:
        return json.dumps(
            {
                "metadata": {
                    "generated_at": datetime.now(timezone.utc).isoformat(),
                    "rtlguard_version": "0.1.0",
                    **self.metadata,
                },
                "findings": [f.__dict__ for f in self.findings],
            },
            indent=2,
        )

    def to_sarif(self) -> str:
        return json.dumps(_to_sarif(self), indent=2)

    def write(self, base_path: str | Path, *, formats: tuple[str, ...] = ("md", "json", "sarif")) -> list[Path]:
        out: list[Path] = []
        base = Path(base_path)
        ensure_dir(base.parent)
        for fmt in formats:
            if fmt == "md":
                p = base.with_suffix(".md")
                p.write_text(self.to_markdown(), encoding="utf-8")
            elif fmt == "json":
                p = base.with_suffix(".json")
                p.write_text(self.to_json(), encoding="utf-8")
            elif fmt == "sarif":
                p = base.with_suffix(".sarif.json")
                p.write_text(self.to_sarif(), encoding="utf-8")
            else:
                raise ValueError(f"Unknown report format: {fmt}")
            out.append(p)
            LOG.info("Wrote report: %s", p)
        return out


# ---------------------------------------------------------------------------
# Convenience wrappers
# ---------------------------------------------------------------------------


def render_markdown_report(findings: list[Finding], **meta: Any) -> str:
    return ReportBuilder(findings=findings, metadata=meta).to_markdown()


def render_json_report(findings: list[Finding], **meta: Any) -> str:
    return ReportBuilder(findings=findings, metadata=meta).to_json()


def render_sarif_report(findings: list[Finding], **meta: Any) -> str:
    return ReportBuilder(findings=findings, metadata=meta).to_sarif()


def _to_sarif(builder: ReportBuilder) -> dict:
    results = []
    for f in builder.findings:
        if f.verdict != "trojan":
            continue
        results.append(
            {
                "ruleId": f.rule_id,
                "level": "error" if f.probability > 0.8 else "warning",
                "message": {"text": f"Probable hardware trojan (p={f.probability:.2f})"},
                "locations": [
                    {
                        "physicalLocation": {
                            "artifactLocation": {"uri": f.file_path},
                        }
                    }
                ],
                "properties": {
                    "probability": f.probability,
                    "confidence": f.confidence,
                    "top_features": [
                        {"feature": name, "importance": imp} for name, imp in f.top_features[:5]
                    ],
                },
            }
        )
    return {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "RTLGuard",
                        "version": "0.1.0",
                        "informationUri": "https://github.com/<your-username>/rtlguard",
                    }
                },
                "results": results,
            }
        ],
    }
