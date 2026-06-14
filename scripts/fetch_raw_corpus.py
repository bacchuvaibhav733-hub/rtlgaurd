#!/usr/bin/env python
"""Fetch (or update) a small corpus of benign Verilog designs.

By default this script pulls the same open-source designs that ship with
RTLGuard's ``rtl/targets/`` tree. Extend ``CORPUS`` below to add more
sources — keep the total compressed size below 5 MB to satisfy the
repository's release budget.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

# Each entry: (relative target path, source URL, archive format)
CORPUS: list[tuple[str, str, str]] = [
    # Add licensed downloads here, e.g.:
    # ("data/raw/ibex",   "https://github.com/lowRISC/ibex/archive/refs/heads/master.tar.gz", "tar.gz"),
]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("data/raw"))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if not CORPUS:
        print("No external corpus configured. Use the in-tree `rtl/targets/` designs.")
        return 0

    args.out.mkdir(parents=True, exist_ok=True)
    for rel, url, fmt in CORPUS:
        target = args.out / rel
        if target.exists():
            print(f"✓ {target} already present")
            continue
        if args.dry_run:
            print(f"[dry-run] would fetch {url} → {target}")
            continue
        print(f"↓ fetching {url}")
        # Real fetcher would use urllib or requests; left as an exercise.
        # Keeping the in-tree designs is the supported, reproducible path.
        _ = shutil.which
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
