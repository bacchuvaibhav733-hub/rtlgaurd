"""End-to-end pipeline test (slow)."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.slow
@pytest.mark.integration
def test_full_pipeline_runs(tmp_path: Path) -> None:
    """Smoke-test the bash pipeline using a temp HOME so we don't pollute the repo."""
    if shutil.which("bash") is None:
        pytest.skip("bash not available on this system")
    env_home = tmp_path / "home"
    env_home.mkdir()
    rc = subprocess.call(
        ["bash", "scripts/run_full_pipeline.sh"],
        cwd=REPO_ROOT,
        env={"HOME": str(env_home), "PATH": __import__("os").environ.get("PATH", "")},
    )
    assert rc == 0, "pipeline script exited with a non-zero status"
