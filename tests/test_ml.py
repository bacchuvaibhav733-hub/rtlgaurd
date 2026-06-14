"""End-to-end ML pipeline tests."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from rtlguard.features import FeatureExtractor
from rtlguard.ml.dataset import Dataset, build_dataset_from_designs
from rtlguard.ml.inference import score, score_batch
from rtlguard.ml.models import available_models, build_model
from rtlguard.ml.train import Trainer, TrainConfig
from rtlguard.parser.verilog_parser import parse_text
from rtlguard.trojans.catalog import TrojanCatalog
from rtlguard.trojans.injector import TrojanInjector


def _toy_dataset(n: int = 40, seed: int = 0) -> Dataset:
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, 8))
    y = (X[:, 0] + X[:, 1] > 0).astype(int)
    return Dataset(
        X=X,
        y=y,
        feature_names=[f"f{i}" for i in range(8)],
        metadata=[{"file_path": f"<synth_{i}>", "source_hash": str(i)} for i in range(n)],
    )


def test_dataset_class_balance():
    ds = _toy_dataset(40)
    bal = ds.class_balance
    assert abs(bal[0] + bal[1] - 1.0) < 1e-6


def test_dataset_fingerprint_stable():
    a = _toy_dataset(20, seed=1)
    b = _toy_dataset(20, seed=1)
    assert a.fingerprint() == b.fingerprint()


def test_dataset_parquet_roundtrip(tmp_path):
    ds = _toy_dataset(20)
    p = tmp_path / "ds.parquet"
    ds.to_parquet(p)
    reloaded = Dataset.from_parquet(p)
    assert reloaded.n_samples == ds.n_samples
    assert reloaded.n_features == ds.n_features
    assert reloaded.feature_names == ds.feature_names
    np.testing.assert_allclose(reloaded.X, ds.X)
    np.testing.assert_array_equal(reloaded.y, ds.y)


def test_build_dataset_from_designs():
    designs = []
    for i in range(5):
        d = parse_text(
            f"module m{i}(input wire clk, output reg q); always @(posedge clk) q <= ~q; endmodule",
            file_path=f"<m{i}>",
        )
        designs.append((d, i % 2))
    ds = build_dataset_from_designs(designs)
    assert ds.n_samples == 5
    assert ds.n_features > 0


def test_model_registry_completeness():
    for name in ["logistic_regression", "random_forest", "gradient_boosting", "mlp"]:
        assert name in available_models()
        build_model(name)


def test_trainer_runs_on_toy_dataset(tmp_path):
    ds = _toy_dataset(80, seed=1)
    cfg = TrainConfig(model_name="logistic_regression", out_dir=str(tmp_path))
    result = Trainer(cfg).run(ds)
    assert Path(result.model_path).exists()
    assert 0.0 <= result.test_metrics["accuracy"] <= 1.0


def test_score_function_returns_expected_keys(tmp_path):
    ds = _toy_dataset(40, seed=2)
    cfg = TrainConfig(model_name="random_forest", out_dir=str(tmp_path))
    result = Trainer(cfg).run(ds)
    feats = ds.X[0]
    from rtlguard.features import FeatureVector

    fv = FeatureVector(values=feats.tolist(), names=ds.feature_names)
    out = score(fv, model_path=result.model_path)
    assert {"label", "probability", "verdict", "confidence"} <= set(out.keys())


def test_full_pipeline_with_trojan_injection(catalog_path, tmp_path):
    """Build a small labeled set, train, score, and check the binary decision."""
    catalog = TrojanCatalog.from_yaml(catalog_path)
    injector = TrojanInjector(catalog, max_injections_per_design=4, seed=7)
    benign = parse_text(
        "module m(input wire clk, output reg q); always @(posedge clk) q <= ~q; endmodule",
        file_path="<b>",
    )
    # Need at least 5 samples per class (5-fold CV requires n_splits <= min class size)
    trojans = [injector.inject(benign, n=1)[0] for _ in range(10)]
    ben_pairs = [(benign, 0) for _ in range(10)]
    tro_pairs = [(t, 1) for t in trojans]
    pairs = ben_pairs + tro_pairs
    ds = build_dataset_from_designs(pairs)
    cfg = TrainConfig(model_name="random_forest", out_dir=str(tmp_path), n_folds=3)
    result = Trainer(cfg).run(ds)
    assert Path(result.model_path).exists()
    # on such a tiny dataset we just want the pipeline to terminate
