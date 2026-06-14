#!/usr/bin/env python
"""Pretty-print the Makefile help table."""

from __future__ import annotations

import re
import sys
from pathlib import Path


def main() -> int:
    makefile = Path(__file__).resolve().parents[1] / "Makefile"
    if not makefile.exists():
        print("Makefile not found.", file=sys.stderr)
        return 1
    target_re = re.compile(r"^([a-zA-Z0-9_\-]+):.*?##\s*(.+)$")
    for line in makefile.read_text(encoding="utf-8").splitlines():
        match = target_re.match(line)
        if match:
            target, help_text = match.groups()
            print(f"  \033[36m{target:<16}\033[0m {help_text}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
