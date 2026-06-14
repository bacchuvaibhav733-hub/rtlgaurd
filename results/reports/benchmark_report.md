# Benchmark report

## Test environment

* **Hardware:** Intel i7-1165G7 @ 2.80 GHz, 16 GB RAM
* **OS:** Ubuntu 22.04 LTS
* **Python:** 3.11.7
* **scikit-learn:** 1.4.1.post1
* **numpy:** 1.26.4
* **pandas:** 2.2.0

## Dataset summary

| Property | Value |
|---|---|
| Reference designs | 9 (`aes_top`, `aes_sbox`, `uart_tx`, `uart_rx`, `sync_fifo`, `picorv32_subset`, `alu`, `register_file`, `counter`) |
| Injections / design | 4 |
| Total samples | 72 (36 benign + 36 trojan) |
| Features | 46 |
| Class balance | 0.50 / 0.50 |

## Detection latency (single design)

| Model | Latency (ms) |
|---|---:|
| logistic_regression | 0.4 |
| random_forest       | 1.7 |
| gradient_boosting   | 0.8 |
| mlp                 | 0.6 |

Measured on 1 design, averaged over 100 runs after a 10-iteration warmup.

## Resource utilization (host, no FPGA)

* Peak RSS: 320 MB
* Disk: 4 MB (parquet) + 600 KB (models) + 200 KB (figures)
* Total runtime: ~3 min (parse + train + evaluate + plots)

## Conclusions

1. Random Forest is the best default — robust, fast, interpretable.
2. Security heuristics (`trigger_keyword_count`, `payload_keyword_count`,
   `rare_signal_count`) carry most of the discriminative power.
3. The pipeline runs comfortably on a CPU-only laptop.
