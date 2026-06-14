"""Machine learning subsystem: dataset, training, evaluation, inference."""

from rtlguard.ml.dataset import Dataset, build_dataset_from_designs
from rtlguard.ml.models import MODEL_REGISTRY, available_models, build_model
from rtlguard.ml.train import Trainer, TrainConfig
from rtlguard.ml.evaluate import Evaluator, EvalReport
from rtlguard.ml.inference import score, score_batch

__all__ = [
    "Dataset",
    "build_dataset_from_designs",
    "MODEL_REGISTRY",
    "available_models",
    "build_model",
    "Trainer",
    "TrainConfig",
    "Evaluator",
    "EvalReport",
    "score",
    "score_batch",
]
