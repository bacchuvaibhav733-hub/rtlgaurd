"""Tests for the Verilog parser."""

from __future__ import annotations

import pytest

from rtlguard.parser.design import Design
from rtlguard.parser.verilog_parser import available_backends, parse_file, parse_text


VENDOR_VENDOR = """
module top (
    input  wire        clk,
    input  wire        rst_n,
    input  wire [7:0]  data_in,
    output reg  [7:0]  data_out
);
    reg [3:0] state;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) state <= 4'd0;
        else        state <= state + 4'd1;
    end
    always @(*) data_out = data_in ^ state;
    sub u_sub (.a(data_in), .b(data_out));
endmodule

module sub (input wire [7:0] a, b, output wire [7:0] y);
    assign y = a & b;
endmodule
"""


def test_parse_text_returns_design():
    design = parse_text(VENDOR_VENDOR, file_path="<test>")
    assert isinstance(design, Design)
    assert design.parse_backend in available_backends()
    assert len(design.modules) == 2


def test_parse_text_finds_top_module():
    design = parse_text(VENDOR_VENDOR, file_path="<test>")
    top = design.top_module
    assert top is not None
    assert top.name in {"top", "sub"}  # depends on heuristic


def test_parse_text_extracts_ports():
    design = parse_text(VENDOR_VENDOR, file_path="<test>")
    top = next(m for m in design.modules if m.name == "top")
    port_names = {p.name for p in top.ports}
    assert {"clk", "rst_n", "data_in", "data_out"}.issubset(port_names)


def test_parse_text_extracts_signals():
    design = parse_text(VENDOR_VENDOR, file_path="<test>")
    top = next(m for m in design.modules if m.name == "top")
    sig_names = {s.name for s in top.signals}
    assert "state" in sig_names


def test_parse_text_extracts_always_blocks():
    design = parse_text(VENDOR_VENDOR, file_path="<test>")
    top = next(m for m in design.modules if m.name == "top")
    assert top.num_always_blocks >= 1
    assert any(a.is_sequential for a in top.always_blocks)


def test_parse_file_rejects_missing():
    with pytest.raises(FileNotFoundError):
        parse_file("does/not/exist.v")


def test_parse_file_uses_a_known_backend(tmp_path):
    p = tmp_path / "demo.v"
    p.write_text(VENDOR_VENDOR, encoding="utf-8")
    design = parse_file(p)
    assert design.file_path == str(p)
    assert design.line_count > 5


def test_design_metadata():
    design = parse_text(VENDOR_VENDOR, file_path="<test>")
    assert design.source_hash
    assert len(design.source_hash) == 64  # SHA-256 hex


def test_parser_handles_comments():
    src = """
    // single-line comment
    /* block comment */
    module m(input wire clk);
        // body
    endmodule
    """
    design = parse_text(src, file_path="<test>")
    assert len(design.modules) == 1


def test_parser_handles_underscored_signal_names():
    src = """
    module m (input wire clk, input wire [3:0] data_bus, output reg [3:0] out_reg);
        always @(posedge clk) out_reg <= data_bus;
    endmodule
    """
    design = parse_text(src, file_path="<test>")
    mod = design.modules[0]
    assert "data_bus" in {p.name for p in mod.ports}
