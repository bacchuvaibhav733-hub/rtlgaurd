# Trojan catalog

The catalog is the single source of truth for trojan families used in
RTLGuard. It is loaded from
[`../configs/trojan_catalog.yaml`](../configs/trojan_catalog.yaml) and
exposed programmatically as a list of `TrojanSpec` dataclasses.

## Families at a glance

| ID | Family | Trigger | Payload | Severity | Template |
|---|---|---|---|---|---|
| T0001 | always_on              | combinational tautology              | fixed output override        | medium   | `payload_always_on.v` |
| T0002 | counter_trigger        | N-cycle counter                      | state corruption             | high     | `payload_trigger_counter.v` |
| T0003 | sensor_trigger         | rare physical/environmental condition | side-channel leakage         | high     | `payload_trigger_sensor.v` |
| T0004 | combinational_trigger  | magic input pattern (e.g. 0xDEADBEEF) | backdoor FSM transition      | critical | `payload_combinational_trigger.v` |
| T0005 | payload_leakage        | FSM/state                            | secret-bit-by-bit exfil      | critical | `payload_leakage.v` |
| T0006 | denial_of_service      | rare sequence of operations          | clock freeze / FSM stall     | high     | `payload_dos.v` |
| T0007 | functional_change      | specific input pattern               | arithmetic/logic override    | critical | `payload_functional_change.v` |
| T0008 | performance_degradation| post-activation steady state          | throttled throughput         | medium   | `payload_perf_degradation.v` |

## References

* [Trust-HUB](https://trust-hub.org) — academic hardware trojan benchmark suite
* [OpenTitan threat model](https://opentitan.org/book/doc/security.html)
* Salmani, H., & Tehranipoor, M. (2018). *Circuit Reliability: From
  Transistors to Hardware Trojans*. Springer.
* Tehranipoor, M., & Koushanfar, F. (2010). A survey of hardware trojan
  taxonomy and detection. *IEEE Design & Test of Computers*.

## Adding a family

1. Edit `configs/trojan_catalog.yaml` and append a new entry.
2. Add a reference template under `rtl/trojan_templates/`.
3. Open an issue using the *Trojan catalog addition* template.
4. Re-run `make pipeline` and update `docs/results.md`.

## Severity policy

| Severity | Definition | Example |
|---|---|---|
| critical | Undetectable in normal testing; exfiltrates secrets or grants unauthorized access | T0004, T0005, T0007 |
| high     | Triggers under rare conditions; visible only on long simulations | T0002, T0003, T0006 |
| medium   | Reduces performance or causes partial functional impact | T0001, T0008 |
| low      | Cosmetic or non-functional effects | n/a in default catalog |
