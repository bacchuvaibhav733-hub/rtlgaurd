# 🛡️ RTLGuard — Security Analysis Report

> **Generated:** 2026-06-14T08:36:46.963301+00:00
> **RTLGuard version:** 0.1.0
> **Model:** random_forest (AUC ≈ n/a)
## Summary

| Metric | Value |
|---|---:|
| Designs analyzed | 1 |
| Trojans detected | 0 |
| Benign | 1 |

## Findings

### 1. `rtl\targets\aes128\aes_top.v`

- **Verdict:** `benign`
- **Probability of trojan:** `0.335`
- **Confidence:** `0.665`


#### Explanation

- Model predicts verdict='benign' with probability 0.335.
- Inspect top features for suspicious signal patterns.

---

_Report produced by RTLGuard. See `docs/methodology.md` for the underlying analysis._