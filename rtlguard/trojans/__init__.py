"""Hardware trojan catalog and synthetic injection utilities.

The catalog is loaded from a YAML file (:file:`configs/trojan_catalog.yaml`)
and represented in-memory as :class:`TrojanSpec` dataclasses. The injector
inserts these specs into benign designs to build a labeled training set.
"""

from rtlguard.trojans.catalog import TrojanCatalog, TrojanSpec
from rtlguard.trojans.injector import TrojanInjector
from rtlguard.trojans.taxonomy import TrojanFamily, Severity

__all__ = [
    "TrojanCatalog",
    "TrojanSpec",
    "TrojanInjector",
    "TrojanFamily",
    "Severity",
]
