"""Tests for the trojan catalog and synthetic injector."""

from __future__ import annotations

import pytest

from rtlguard.parser.verilog_parser import parse_text
from rtlguard.trojans.catalog import TrojanCatalog
from rtlguard.trojans.injector import TrojanInjector
from rtlguard.trojans.taxonomy import Severity, TrojanFamily


def test_catalog_loads_yaml(catalog_path):
    catalog = TrojanCatalog.from_yaml(catalog_path)
    assert len(catalog) >= 6
    ids = [s.id for s in catalog.specs]
    assert "T0001" in ids
    assert "T0004" in ids


def test_catalog_severity_parsed(catalog_path):
    catalog = TrojanCatalog.from_yaml(catalog_path)
    for spec in catalog:
        assert spec.severity in {s for s in Severity}


def test_catalog_by_family(catalog_path):
    catalog = TrojanCatalog.from_yaml(catalog_path)
    by_family = catalog.by_family(TrojanFamily.COUNTER_TRIGGER)
    assert all(s.family == TrojanFamily.COUNTER_TRIGGER for s in by_family)


def test_catalog_summary_table(catalog_path):
    catalog = TrojanCatalog.from_yaml(catalog_path)
    table = catalog.summary_table()
    assert "| ID |" in table
    assert "T0001" in table


def test_injector_returns_new_design(catalog_path):
    catalog = TrojanCatalog.from_yaml(catalog_path)
    injector = TrojanInjector(catalog, max_injections_per_design=1, seed=123)
    design = parse_text(
        "module m(input wire clk, output reg q); always @(posedge clk) q <= ~q; endmodule",
        file_path="<test>",
    )
    trojan_design, record = injector.inject(design, n=1)
    assert record.is_trojan
    assert trojan_design.file_path == design.file_path
    assert trojan_design is not design  # immutability
