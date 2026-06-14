"""Enums for trojan taxonomy."""

from __future__ import annotations

from enum import Enum


class TrojanFamily(str, Enum):
    ALWAYS_ON = "always_on"
    COUNTER_TRIGGER = "counter_trigger"
    SENSOR_TRIGGER = "sensor_trigger"
    COMBINATIONAL_TRIGGER = "combinational_trigger"
    PAYLOAD_LEAKAGE = "payload_leakage"
    DENIAL_OF_SERVICE = "denial_of_service"
    FUNCTIONAL_CHANGE = "functional_change"
    PERFORMANCE_DEGRADATION = "performance_degradation"


class Severity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"
