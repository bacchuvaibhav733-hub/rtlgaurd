"""Shared pytest fixtures."""

from __future__ import annotations

from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
RTL_DIR = REPO_ROOT / "rtl" / "targets"
TROJAN_DIR = REPO_ROOT / "rtl" / "trojan_templates"
CATALOG_PATH = REPO_ROOT / "configs" / "trojan_catalog.yaml"


@pytest.fixture(scope="session")
def repo_root() -> Path:
    return REPO_ROOT


@pytest.fixture(scope="session")
def rtl_dir() -> Path:
    return RTL_DIR


@pytest.fixture(scope="session")
def trojan_dir() -> Path:
    return TROJAN_DIR


@pytest.fixture(scope="session")
def catalog_path() -> Path:
    return CATALOG_PATH
