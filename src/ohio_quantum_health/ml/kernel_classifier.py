"""Small, auditable kernel classifier suitable for QPU-sized experiments."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from ohio_quantum_health.quantum.contracts import SimilarityKernel


@dataclass(frozen=True, slots=True)
class LabeledExample:
    features: tuple[float, ...]
    outbreak: bool


class KernelMeanClassifier:
    """Compare a sample with the positive and negative class kernel means."""

    def __init__(self, kernel: SimilarityKernel) -> None:
        self._kernel = kernel
        self._examples: tuple[LabeledExample, ...] = ()

    @property
    def model_version(self) -> str:
        return f"kernel-mean-v1:{self._kernel.name}"

    def fit(self, examples: Sequence[LabeledExample]) -> None:
        if not examples:
            raise ValueError("training examples cannot be empty")
        if {example.outbreak for example in examples} != {False, True}:
            raise ValueError("training examples must contain both classes")
        dimensions = {len(example.features) for example in examples}
        if len(dimensions) != 1:
            raise ValueError("training examples must have equal dimensions")
        self._examples = tuple(examples)

    def predict_probability(self, features: Sequence[float]) -> float:
        if not self._examples:
            raise RuntimeError("fit must be called before prediction")
        scores: dict[bool, list[float]] = {False: [], True: []}
        for example in self._examples:
            scores[example.outbreak].append(self._kernel.evaluate(features, example.features))
        negative = sum(scores[False]) / len(scores[False])
        positive = sum(scores[True]) / len(scores[True])
        total = negative + positive
        return 0.5 if total == 0 else positive / total

