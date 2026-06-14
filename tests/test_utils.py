"""Tests for utility helpers."""

from __future__ import annotations

from rtlguard.utils.io import (
    ensure_dir,
    file_sha256,
    read_json,
    stable_hash,
    write_json,
)


def test_ensure_dir_creates_path(tmp_path):
    p = tmp_path / "deep" / "nested"
    out = ensure_dir(p)
    assert out.exists()
    assert out.is_dir()


def test_write_and_read_json(tmp_path):
    obj = {"a": 1, "b": [1, 2, 3]}
    p = tmp_path / "x.json"
    write_json(obj, p)
    assert p.exists()
    assert read_json(p) == obj


def test_file_sha256_matches(tmp_path):
    p = tmp_path / "f.bin"
    p.write_bytes(b"rtlguard")
    assert file_sha256(p) == file_sha256(p)


def test_stable_hash_is_deterministic():
    obj = {"b": 1, "a": 2}
    assert stable_hash(obj) == stable_hash(obj)


def test_stable_hash_depends_on_content():
    assert stable_hash({"a": 1}) != stable_hash({"a": 2})
