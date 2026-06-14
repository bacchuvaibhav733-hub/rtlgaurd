"""Logging utilities — a single configured logger for the whole package."""

from __future__ import annotations

import logging
import os
import sys

_INITIALIZED = False

_LEVELS = {
    "CRITICAL": logging.CRITICAL,
    "ERROR": logging.ERROR,
    "WARNING": logging.WARNING,
    "INFO": logging.INFO,
    "DEBUG": logging.DEBUG,
}


def _configure_root() -> None:
    global _INITIALIZED
    if _INITIALIZED:
        return
    level_name = os.environ.get("RTLGUARD_LOG_LEVEL", "INFO").upper()
    level = _LEVELS.get(level_name, logging.INFO)
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(
        logging.Formatter(
            "%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
            datefmt="%H:%M:%S",
        )
    )
    root = logging.getLogger("rtlguard")
    root.setLevel(level)
    if not root.handlers:
        root.addHandler(handler)
    root.propagate = False
    _INITIALIZED = True


def get_logger(name: str) -> logging.Logger:
    _configure_root()
    return logging.getLogger(f"rtlguard.{name}")
