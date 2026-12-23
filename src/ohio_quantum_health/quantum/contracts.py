"""Stable interface between forecasting code and quantum execution backends."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol


class SimilarityKernel(Protocol):
    @property
    def name(self) -> str: ...

    def evaluate(self, left: Sequence[float], right: Sequence[float]) -> float: ...

