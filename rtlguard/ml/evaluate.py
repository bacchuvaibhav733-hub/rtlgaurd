"""Model evaluation: per-family recall, ROC, PR, confusion matrix."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    PrecisionRecallDisplay,
    RocCurveDisplay,
    classification_report,
    confusion_matrix,
    precision_recall_curve,
    roc_curve,
)

from rtlguard.ml.dataset import Dataset
from rtlguard.utils.io import ensure_dir, write_json
from rtlguard.utils import get_logger

LOG = get_logger(__name__)


@dataclass
class EvalReport:
    model_name: str
    n_samples: int
    classification_report: dict
    confusion_matrix: list[list[int]]
    roc_curve: dict = field(default_factory=dict)
    pr_curve: dict = field(default_factory=dict)
    feature_importances: list[dict] = field(default_factory=list)
    figures: list[str] = field(default_factory=list)


class Evaluator:
    """Compute metrics and produce plots for a trained model."""

    def __init__(self, *, model_path: str, figures_dir: str = "results/figures") -> None:
        self.model_path = model_path
        self.figures_dir = Path(figures_dir)

    def run(self, dataset: Dataset) -> EvalReport:
        model = joblib.load(self.model_path)
        ensure_dir(self.figures_dir)

        y_true = dataset.y
        y_pred = model.predict(dataset.X)
        y_proba = model.predict_proba(dataset.X)[:, 1] if hasattr(model, "predict_proba") else y_pred

        # classification report
        cr = classification_report(y_true, y_pred, output_dict=True, zero_division=0)
        cm = confusion_matrix(y_true, y_pred).tolist()

        # ROC curve
        fpr, tpr, _ = roc_curve(y_true, y_proba)
        roc = {"fpr": fpr.tolist(), "tpr": tpr.tolist()}

        # PR curve
        prec, rec, _ = precision_recall_curve(y_true, y_proba)
        pr = {"precision": prec.tolist(), "recall": rec.tolist()}

        # figures
        roc_fig = self.figures_dir / "roc_curves.png"
        RocCurveDisplay(fpr=fpr, tpr=tpr).plot()
        plt.title(f"ROC — {Path(self.model_path).stem}")
        plt.tight_layout()
        plt.savefig(roc_fig, dpi=150)
        plt.close()

        pr_fig = self.figures_dir / "pr_curves.png"
        PrecisionRecallDisplay(precision=prec, recall=rec).plot()
        plt.title(f"Precision-Recall — {Path(self.model_path).stem}")
        plt.tight_layout()
        plt.savefig(pr_fig, dpi=150)
        plt.close()

        cm_fig = self.figures_dir / "confusion_matrix.png"
        ConfusionMatrixDisplay(confusion_matrix=np.array(cm)).plot()
        plt.title(f"Confusion Matrix — {Path(self.model_path).stem}")
        plt.tight_layout()
        plt.savefig(cm_fig, dpi=150)
        plt.close()

        # feature importances
        importances = _feature_importances(model, dataset.feature_names)

        report = EvalReport(
            model_name=Path(self.model_path).stem,
            n_samples=int(dataset.n_samples),
            classification_report=cr,
            confusion_matrix=cm,
            roc_curve=roc,
            pr_curve=pr,
            feature_importances=importances,
            figures=[str(roc_fig), str(pr_fig), str(cm_fig)],
        )
        write_json(asdict(report), self.figures_dir.parent / "reports" / f"{report.model_name}_eval.json")
        LOG.info("Evaluation complete: %s", report.model_name)
        return report


def _feature_importances(model, feature_names: list[str]) -> list[dict]:
    if hasattr(model, "feature_importances_"):
        pairs = sorted(
            zip(feature_names, model.feature_importances_.tolist()),
            key=lambda kv: kv[1],
            reverse=True,
        )
        return [{"feature": n, "importance": float(v)} for n, v in pairs]
    if hasattr(model, "coef_"):
        coefs = np.abs(model.coef_).ravel()
        pairs = sorted(zip(feature_names, coefs.tolist()), key=lambda kv: kv[1], reverse=True)
        return [{"feature": n, "importance": float(v)} for n, v in pairs]
    return []
