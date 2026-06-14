# Results

This directory holds the artifacts produced by `make pipeline`.

## Layout

```
results/
├── figures/         # PNG plots (ROC, PR, confusion matrix, ...)
├── tables/          # Markdown / CSV summary tables
├── reports/         # Per-model JSON, demo Markdown report, benchmark report
└── README.md        # (this file)
```

## Regeneration

```bash
make pipeline
```

Removes nothing — it overwrites files in place. Use `make clean` to
remove `__pycache__`, `build/`, etc. The `data/processed/`,
`models/`, and `results/` directories are not touched by `make clean`.
