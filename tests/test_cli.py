"""Tests for the CLI."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner

from rtlguard.cli import main


def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(main, ["--help"])
    assert result.exit_code == 0
    assert "RTLGuard" in result.output


def test_cli_features_outputs_json(tmp_path):
    src = tmp_path / "demo.v"
    src.write_text(
        "module m(input wire clk, output reg q); always @(posedge clk) q <= ~q; endmodule",
        encoding="utf-8",
    )
    runner = CliRunner()
    result = runner.invoke(main, ["features", str(src)])
    assert result.exit_code == 0
    # Extract the JSON object (everything from the first '[' to the matching ']')
    out = result.output
    start = out.find("[")
    end = out.rfind("]") + 1
    data = json.loads(out[start:end])
    assert isinstance(data, list)
    assert "num_signals" in data[0]


def test_cli_features_csv(tmp_path):
    src = tmp_path / "demo.v"
    src.write_text(
        "module m(input wire clk, output reg q); always @(posedge clk) q <= ~q; endmodule",
        encoding="utf-8",
    )
    out = tmp_path / "out.csv"
    runner = CliRunner()
    result = runner.invoke(main, ["features", str(src), "--csv", str(out)])
    assert result.exit_code == 0
    assert out.exists()
    content = out.read_text()
    assert "num_signals" in content
