import json

with open('models/all_models_summary.json') as f:
    data = json.load(f)
for m in data:
    cv = m['cv_scores']
    print(f"{m['model']:25s}  CV f1={cv['f1']['mean']:.3f} +/- {cv['f1']['std']:.3f}  CV auc={cv['roc_auc']['mean']:.3f} +/- {cv['roc_auc']['std']:.3f}")
