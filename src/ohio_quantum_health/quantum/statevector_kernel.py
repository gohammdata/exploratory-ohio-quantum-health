"""Exact Qiskit statevector implementation for development and reproducible tests."""

from __future__ import annotations

from collections.abc import Sequence

from ohio_quantum_health.quantum.feature_map import build_feature_map


class StatevectorQuantumKernel:
    def __init__(self, repetitions: int = 2) -> None:
        self._repetitions = repetitions

    @property
    def name(self) -> str:
        return f"qiskit-statevector-fidelity-r{self._repetitions}"

    def evaluate(self, left: Sequence[float], right: Sequence[float]) -> float:
        from qiskit.quantum_info import Statevector

        if len(left) != len(right):
            raise ValueError("feature vectors must have the same dimension")
        left_state = Statevector.from_instruction(build_feature_map(left, self._repetitions)).data
        right_state = Statevector.from_instruction(build_feature_map(right, self._repetitions)).data
        overlap = sum(a.conjugate() * b for a, b in zip(left_state, right_state, strict=True))
        return min(1.0, max(0.0, float(abs(overlap) ** 2)))

