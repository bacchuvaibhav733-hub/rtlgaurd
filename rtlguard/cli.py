"""Command-line interface for RTLGuard.

Subcommands:

* ``analyze``    — score a single Verilog file
* ``features``   — extract features only
* ``train``      — train a model
* ``evaluate``   — evaluate a trained model
* ``synth-trojans`` — generate synthetic trojan variants
* ``pipeline``   — run the full reproducible pipeline
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import click

from rtlguard import __version__
from rtlguard.features import FeatureExtractor
from rtlguard.ml.dataset import build_dataset_from_designs
from rtlguard.ml.evaluate import Evaluator
from rtlguard.ml.inference import score, score_batch
from rtlguard.ml.train import Trainer, TrainConfig
from rtlguard.parser.verilog_parser import parse_file
from rtlguard.reporting.report import Finding, ReportBuilder
from rtlguard.trojans.catalog import TrojanCatalog
from rtlguard.trojans.injector import TrojanInjector
from rtlguard.utils import get_logger

LOG = get_logger("cli")


@click.group()
@click.version_option(__version__, prog_name="rtlguard")
def main() -> None:
    """🛡️ RTLGuard — AI-assisted hardware trojan detection."""


# ---------------------------------------------------------------------------
# analyze
# ---------------------------------------------------------------------------


@main.command()
@click.argument("verilog_file", type=click.Path(exists=True, dir_okay=False))
@click.option("--model", "model_path", required=True, type=click.Path(exists=True))
@click.option(
    "--report-md",
    type=click.Path(),
    default=None,
    help="Optional path for the Markdown report",
)
@click.option("--top-k", type=int, default=8, show_default=True)
def analyze(verilog_file: str, model_path: str, report_md: str | None, top_k: int) -> None:
    """Score a single Verilog file with a trained model."""
    design = parse_file(verilog_file)
    feats = FeatureExtractor().extract(design)
    result = score(feats, model_path=model_path)
    top_features = _top_features_from_model(model_path, feats, k=top_k)
    finding = Finding(
        file_path=verilog_file,
        verdict=result["verdict"],
        probability=result["probability"],
        confidence=result["confidence"],
        top_features=top_features,
        explanation=_build_explanation(feats, result),
    )
    click.echo(json.dumps(result, indent=2))
    if report_md:
        ReportBuilder(findings=[finding]).write(Path(report_md))
        click.echo(f"📝 Report written to {report_md}", err=True)


# ---------------------------------------------------------------------------
# features
# ---------------------------------------------------------------------------


@main.command()
@click.argument("path", type=click.Path(exists=True))
@click.option("--csv", "csv_path", type=click.Path(), default=None)
def features(path: str, csv_path: str | None) -> None:
    """Extract features for one file or every ``.v`` under a directory."""
    p = Path(path)
    files = [p] if p.is_file() else sorted(p.rglob("*.v"))
    if not files:
        raise click.UsageError(f"No Verilog files found under {path}")
    extractor = FeatureExtractor()
    rows = []
    for f in files:
        try:
            design = parse_file(f)
            fv = extractor.extract(design)
            row = fv.as_dict()
            row["__file__"] = str(f)
            rows.append(row)
        except Exception as exc:  # noqa: BLE001
            LOG.warning("Failed on %s: %s", f, exc)
    if csv_path:
        import csv

        with open(csv_path, "w", newline="", encoding="utf-8") as out:
            writer = csv.DictWriter(out, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
        click.echo(f"📊 Features written to {csv_path}")
    else:
        click.echo(json.dumps(rows, indent=2))


# ---------------------------------------------------------------------------
# train
# ---------------------------------------------------------------------------


@main.command()
@click.option("--config", "config_path", type=click.Path(exists=True))
@click.option("--data", "data_path", type=click.Path(exists=True), required=True)
@click.option("--out", "out_dir", type=click.Path(), default="models")
@click.option("--model", "model_name", default="random_forest", show_default=True)
def train(config_path: str | None, data_path: str, out_dir: str, model_name: str) -> None:
    """Train a model on a labeled dataset."""
    from rtlguard.ml.dataset import Dataset

    dataset = Dataset.from_parquet(data_path)
    cfg = TrainConfig(model_name=model_name, out_dir=out_dir)
    if config_path:
        import yaml

        cfg_dict = yaml.safe_load(Path(config_path).read_text(encoding="utf-8"))
        if model_name in cfg_dict:
            cfg.model_params = cfg_dict[model_name].get("params", {})
            cfg.model_name = model_name
    result = Trainer(cfg).run(dataset)
    click.echo(json.dumps(result.test_metrics, indent=2))


# ---------------------------------------------------------------------------
# evaluate
# ---------------------------------------------------------------------------


@main.command()
@click.option("--model", "model_path", type=click.Path(exists=True), required=True)
@click.option("--data", "data_path", type=click.Path(exists=True), required=True)
@click.option("--figures-dir", type=click.Path(), default="results/figures")
def evaluate(model_path: str, data_path: str, figures_dir: str) -> None:
    """Evaluate a trained model on a labeled dataset."""
    from rtlguard.ml.dataset import Dataset

    dataset = Dataset.from_parquet(data_path)
    report = Evaluator(model_path=model_path, figures_dir=figures_dir).run(dataset)
    click.echo(json.dumps(report.classification_report, indent=2))


# ---------------------------------------------------------------------------
# synth-trojans
# ---------------------------------------------------------------------------


@main.command(name="synth-trojans")
@click.option("--catalog", "catalog_path", type=click.Path(exists=True), required=True)
@click.option("--targets", "targets_path", type=click.Path(exists=True), required=True)
@click.option("--out", "out_dir", type=click.Path(), required=True)
def synth_trojans(catalog_path: str, targets_path: str, out_dir: str) -> None:
    """Generate synthetic trojan variants for every target design."""
    catalog = TrojanCatalog.from_yaml(catalog_path)
    injector = TrojanInjector(catalog)
    designs = [parse_file(p) for p in sorted(Path(targets_path).rglob("*.v"))]
    records = injector.inject_all(designs, out_dir=out_dir)
    click.echo(f"💉 Generated {len(records)} injected designs in {out_dir}")


# ---------------------------------------------------------------------------
# pipeline
# ---------------------------------------------------------------------------


@main.command()
@click.option("--config", "config_path", type=click.Path(exists=True), default="configs/default.yaml")
def pipeline(config_path: str) -> None:
    """Run the full reproducible pipeline."""
    import subprocess

    script = Path(__file__).resolve().parents[2] / "scripts" / "run_full_pipeline.sh"
    click.echo(f"▶ Launching {script}")
    rc = subprocess.call(["bash", str(script), "--config", config_path])
    sys.exit(rc)


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


def _top_features_from_model(model_path: str, feats, k: int) -> list[tuple[str, float]]:
    import joblib
    import numpy as np

    model = joblib.load(model_path)
    if not hasattr(model, "feature_importances_") and not hasattr(model, "coef_"):
        return []
    if hasattr(model, "feature_importances_"):
        imps = model.feature_importances_
    else:
        imps = np.abs(model.coef_).ravel()
    pairs = sorted(zip(feats.names, imps.tolist()), key=lambda kv: kv[1], reverse=True)
    return pairs[:k]


def _build_explanation(feats, result: dict) -> list[str]:
    verdict = result["verdict"]
    if verdict == "trojan":
        return [
            f"Model predicts trojan with probability {result['probability']:.2f}.",
            "Review top features in the table above for suspicious signals.",
            "Cross-check suspicious patterns in the source against the trojan catalog.",
        ]
    return [
        f"Model classifies the design as benign (confidence {result['confidence']:.2f}).",
        "No high-importance trojan indicators triggered above the alert threshold.",
    ]


if __name__ == "__main__":  # pragma: no cover
    main()
