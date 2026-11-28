"""Chooses the model strategy served by /v1/predict."""

from multimodalrag.adapters.strategies.baseline import BaselineStrategy
from multimodalrag.domain.ports import ModelStrategy


def build_strategy() -> ModelStrategy:
    return BaselineStrategy()
