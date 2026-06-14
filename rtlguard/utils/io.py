"""Generic helpers shared across the package."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Any

__all__ = [
    "ensure_dir",
    "write_json",
    "read_json",
    "file_sha256",
    "stable_hash",
]


def ensure_dir(path: str | Path) -> Path:
    """Create ``path`` (including parents) and return it as :class:`Path`."""
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def write_json(obj: Any, path: str | Path, *, indent: int = 2) -> Path:
    p = ensure_dir(Path(path).parent) / Path(path).name
    p.write_text(json.dumps(obj, indent=indent, default=str, sort_keys=True), encoding="utf-8")
    return p


def read_json(path: str | Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def file_sha256(path: str | Path, *, chunk: int = 65536) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for buf in iter(lambda: f.read(chunk), b""):
            h.update(buf)
    return h.hexdigest()


def stable_hash(obj: Any) -> str:
    """Deterministic hash for an arbitrary JSON-serializable object."""
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=str).encode()).hexdigest()


def env_flag(name: str, default: bool = False) -> bool:
    val = os.environ.get(name)
    if val is None:
        return default
    return val.lower() in {"1", "true", "yes", "on"}
