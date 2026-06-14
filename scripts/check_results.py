import json
import pandas as pd

with open('models/all_models_summary.json') as f:
    data = json.load(f)
for m in data:
    print(f"{m['model']:25s}  acc={m['test_metrics']['accuracy']:.3f}  f1={m['test_metrics']['f1']:.3f}  auc={m['test_metrics']['roc_auc']:.3f}")
