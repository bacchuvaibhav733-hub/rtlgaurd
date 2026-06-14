# Security Policy

## Supported versions

| Version | Supported |
|---|---|
| 0.1.x   | ✅ Active development |
| < 0.1   | ❌ End of life |

## Reporting a vulnerability

If you discover a security issue in RTLGuard itself, **please do not
file a public issue**. Instead, report it privately:

- Email: **security@rtlguard.dev** (replace with the project's contact)
- Subject: `SECURITY: <short summary>`

You should receive an acknowledgement within 48 hours. We follow a
90-day coordinated disclosure timeline.

## What is *not* in scope

RTLGuard is a **detection** framework. The trojan templates shipped in
[`rtl/trojan_templates/`](rtl/trojan_templates/) are reference
implementations used for testing and are clearly marked with
`` `ifdef RTLGUARD_TROJAN_`` *guards that must be enabled explicitly*. Do
not synthesize them on real hardware.

If you have found a *real-world* hardware trojan in a commercial or
open-source design, please coordinate disclosure with the appropriate
vendor / project maintainer and consider using RTLGuard to detect similar
patterns in other designs.

## Threat model

RTLGuard's design philosophy assumes an attacker who can:

* Modify or insert Verilog/SystemVerilog code in a benign design.
* Trigger malicious behaviour only under rare conditions.
* Stay statistically indistinguishable from legitimate design artifacts.

It does **not** address:

* Side-channel analysis of fabricated silicon.
* Bitstream-level attacks on already-synthesized designs.
* Hardware-level obfuscation (logic locking, encryption, etc.).
