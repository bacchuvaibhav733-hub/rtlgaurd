"""Tests for the feature extractor."""

from __future__ import annotations

import numpy as np

from rtlguard.features import FEATURE_NAMES, FeatureExtractor, FeatureVector
from rtlguard.parser.design import Design
from rtlguard.parser.verilog_parser import parse_text

BENIGN = """
module aes_top (
    input  wire         clk,
    input  wire         rst_n,
    input  wire         start,
    input  wire [127:0] plaintext_in,
    input  wire [127:0] key_in,
    output reg  [127:0] ciphertext_out,
    output reg          ready,
    output reg          valid
);
    reg [1:0] state;
    reg [3:0] round_cnt;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) state <= 2'd0;
        else        state <= state + 2'd1;
    end
    always @(*) ciphertext_out = plaintext_in ^ key_in;
endmodule
"""

TROJAN_LIKE = BENIGN + """
    // backdoor payload
    reg [31:0] trojan_counter;
    wire       trojan_trigger = (trojan_counter == 32'hDEAD_BEEF);
    assign trojan_out = trojan_trigger ? 1'b0 : 1'b1;
"""


def _design(src: str) -> Design:
    return parse_text(src, file_path="<test>")


def test_feature_extractor_returns_vector():
    feats = FeatureExtractor().extract(_design(BENIGN))
    assert isinstance(feats, FeatureVector)
    assert len(feats.values) == len(feats.names) == len(FEATURE_NAMES)


def test_feature_extractor_handles_empty_design():
    empty = Design(file_path="<empty>")
    feats = FeatureExtractor().extract(empty)
    assert len(feats.values) == len(FEATURE_NAMES)


def test_feature_extractor_arrays_are_floats():
    feats = FeatureExtractor().extract(_design(BENIGN))
    arr = feats.as_array()
    assert arr.dtype == np.float64
    assert arr.shape == (len(FEATURE_NAMES),)


def test_feature_extractor_detects_keyword_signal():
    ben = FeatureExtractor().extract(_design(BENIGN))
    tro = FeatureExtractor().extract(_design(TROJAN_LIKE))
    # trojan has both trigger and payload keywords; benign has neither
    assert tro.values[tro.names.index("payload_keyword_count")] >= ben.values[
        ben.names.index("payload_keyword_count")
    ]
    assert tro.values[tro.names.index("trigger_keyword_count")] >= ben.values[
        ben.names.index("trigger_keyword_count")
    ]
    # aggregate score should be higher for the trojan-like design
    ben_score = sum(ben.values)
    tro_score = sum(tro.values)
    assert tro_score > ben_score


def test_feature_extractor_is_deterministic():
    extractor = FeatureExtractor()
    a = extractor.extract(_design(BENIGN))
    b = extractor.extract(_design(BENIGN))
    assert a.as_array().tolist() == b.as_array().tolist()


def test_fingerprint_is_stable():
    extractor = FeatureExtractor()
    a = extractor.fingerprint(_design(BENIGN))
    b = extractor.fingerprint(_design(BENIGN))
    assert a == b
