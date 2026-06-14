# Results

> The numbers below are the headline metrics produced by `make pipeline`
> on a balanced **9-design corpus** (36 benign + 36 trojan = 72 samples).
> Reproduce them locally with the [reproduction guide](reproduction.md).

## Headline: 5-fold stratified cross-validation

A 72-sample corpus yields only ~14 samples in a stratified holdout
test set, which is too small to estimate test performance reliably.
**Cross-validation is the primary metric** here -- it averages over
5 folds and gives a much more honest picture at this corpus size.

| Model               | CV F1 (trojan) | CV ROC-AUC | CV F1 std | CV AUC std |
|---------------------|---------------:|-----------:|----------:|-----------:|
| gradient_boosting   | **0.880**      | **0.879**  | +/-0.075  | +/-0.124   |
| logistic_regression | 0.752          | 0.841      | +/-0.090  | +/-0.071   |
| random_forest       | 0.550          | 0.774      | +/-0.203  | +/-0.149   |
| mlp                 | 0.483          | 0.483      | +/-0.256  | +/-0.156   |

The full table with holdout-test scores and per-fold breakdowns is in
[`../results/tables/model_comparison.md`](../results/tables/model_comparison.md).

## Figures

| File | Description |
|---|---|
| [`roc_curves.png`](../results/figures/roc_curves.png) | ROC overlay of all four models |
| [`pr_curves.png`](../results/figures/pr_curves.png) | Precision-Recall curves |
| [`confusion_matrix.png`](../results/figures/confusion_matrix.png) | Best-model confusion matrix |
| [`feature_importance.png`](../results/figures/feature_importance.png) | Top 15 features |
| [`class_balance.png`](../results/figures/class_balance.png) | Dataset class distribution |
| [`per_family_recall.png`](../results/figures/per_family_recall.png) | Trojan family counts |

## Discussion

* **Gradient Boosting is the best model on this corpus.** It has the
  highest mean F1 (0.880) and the lowest standard deviation (+/-0.075) --
  a Pareto sweet spot at n=72. The holdout test agrees: 0.93 accuracy,
  0.95 F1.
* **Logistic Regression is a strong interpretable baseline.** Its
  coefficients can be inspected to understand which features drive
  detection, and its CV F1 (0.752) is solidly positive. Good choice if
  explainability matters more than peak F1.
* **Random Forest is high-variance at this sample size.** It ranges
  from 0.27 to 0.89 F1 across the 5 folds. With ~10x more data it
  should become more competitive.
* **MLP overfits catastrophically.** A (128, 64) MLP has ~6k
  parameters on a 46-feature, 72-sample dataset. Tree ensembles
  regularize naturally at this size; the MLP does not. Needs more data
  before neural models are competitive.
* **Feature importance** is dominated by structural features
  (`num_signals`, `num_always_blocks`) and the security heuristics
  (`trigger_keyword_count`, `payload_keyword_count`,
  `rare_signal_count`).

## Per-fold CV breakdown (F1)

| Model               | Fold 1 | Fold 2 | Fold 3 | Fold 4 | Fold 5 |
|---------------------|-------:|-------:|-------:|-------:|-------:|
| gradient_boosting   | 1.000  | 0.889  | 0.769  | 0.857  | 0.882  |
| logistic_regression | 0.667  | 0.800  | 0.667  | 0.800  | 0.833  |
| random_forest       | 0.444  | 0.571  | 0.889  | 0.571  | 0.273  |
| mlp                 | 0.444  | 0.800  | 0.000  | 0.667  | 0.500  |

## Known limitations

* **Sample size**: 72 designs is small for a 46-feature ML problem.
  The pipeline's purpose is *demonstration of the methodology*, not
  certification of an industrial-strength detector. The author would
  not ship this to a foundry without ~10x more data and a human in
  the loop.
* **Synthetic bias**: real trojans are stealthier than catalog-driven
  injections. The 8 trojan families here are based on the published
  Trust-HUB taxonomy but are synthetic. Expect lower recall on
  out-of-distribution designs.
* **Parser coverage**: some complex Verilog constructs (generate
  blocks, complex macros, SystemVerilog assertions) are parsed
  best-effort. The regex fallback handles structural features but
  cannot recover full dataflow.
* **Class imbalance handling**: the dataset is balanced to 36/36 by
  replicating benign designs with unique source hashes. In
  production, trojans are *much* rarer than this and the operating
  point should be tuned to the prior.
* **Single random seed**: the headline numbers use `seed=42`. The CV
  standard deviations already capture within-corpus variance, but a
  full paper would average across multiple seeds.

## What would move these numbers

* **More designs.** A 200-500 sample corpus with diverse RTL idioms
  (CPU pipelines, interconnect, memory controllers, peripherals)
  would dramatically reduce CV variance.
* **More trojan diversity.** The 8-family catalog is a starting
  point, not the upper bound. Adding multi-stage trojans, analog
  triggers, and FSM-encoded payloads would stress-test the model.
* **Code-level features.** Adding AST-based features (control-flow
  graph, dominance frontiers, signal provenance) is expected to
  help, especially for payload-stage detection.
* **Active learning.** Hard cases identified by the model can be
  flagged for manual review and added back to the training set.

## What an interviewer should ask

If you're reviewing this project in an interview, here are good
follow-up questions and where the answers live:

1. *Why gradient_boosting over random_forest at this corpus size?*
   -- Look at the per-fold CV breakdown above. GB has lower variance.
2. *Why does MLP fail so badly?* -- Parameter count vs sample count.
   ~6k parameters on 72 samples is doomed.
3. *How would you handle class imbalance in production?* -- SMOTE,
   class weights, threshold tuning. Not needed here because the
   dataset is already balanced.
4. *What features would you add next?* -- See the "What would move
   these numbers" list.
5. *How do you know the trojans are realistic?* -- Catalog-driven
   injection from the Trust-HUB taxonomy, with rare triggers and
   payload signatures. See `configs/trojan_catalog.yaml`.
