"""Tests for the reporting subsystem."""

from __future__ import annotations

import json

from rtlguard.reporting.report import (
    Finding,
    ReportBuilder,
    render_json_report,
    render_markdown_report,
    render_sarif_report,
)


def _finding(verdict: str = "trojan", probability: float = 0.92) -> Finding:
    return Finding(
        file_path="rtl/targets/aes128/aes_top.v",
        verdict=verdict,
        probability=probability,
        confidence=0.93,
        explanation=["Detected a suspicious counter trigger"],
        top_features=[("trigger_keyword_count", 0.42), ("unused_signal_count", 0.31)],
    )


def test_markdown_report_renders():
    md = render_markdown_report([_finding()])
    assert "# 🛡️ RTLGuard" in md
    assert "aes_top.v" in md
    assert "trojan" in md


def test_json_report_is_valid_json():
    js = render_json_report([_finding()], model_name="random_forest")
    data = json.loads(js)
    assert "findings" in data
    assert data["metadata"]["model_name"] == "random_forest"


def test_sarif_report_is_valid_sarif():
    sarif = render_sarif_report([_finding()])
    data = json.loads(sarif)
    assert data["version"] == "2.1.0"
    assert data["runs"][0]["tool"]["driver"]["name"] == "RTLGuard"
    assert data["runs"][0]["results"]


def test_sarif_omits_benign_findings():
    sarif = render_sarif_report([_finding("benign", 0.05)])
    data = json.loads(sarif)
    assert data["runs"][0]["results"] == []


def test_report_builder_writes_files(tmp_path):
    rb = ReportBuilder(findings=[_finding()])
    paths = rb.write(tmp_path / "report")
    suffixes = ["".join(p.suffixes) for p in paths]
    assert ".md" in suffixes
    assert ".json" in suffixes
    assert ".sarif.json" in suffixes
