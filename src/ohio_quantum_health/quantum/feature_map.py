"""Qiskit circuit used to encode one outbreak signature."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from qiskit import QuantumCircuit


def build_feature_map(values: Sequence[float], repetitions: int = 2) -> QuantumCircuit:
    """Return a bound Qiskit circuit with local rotations and ring entanglement."""
    from qiskit import QuantumCircuit

    if not values:
        raise ValueError("at least one feature is required")
    if repetitions < 1:
        raise ValueError("repetitions must be positive")

    circuit = QuantumCircuit(len(values), name="outbreak_feature_map")
    for _ in range(repetitions):
        for qubit, value in enumerate(values):
            circuit.h(qubit)
            circuit.ry(float(value), qubit)
            circuit.rz(float(value * value), qubit)
        for qubit in range(len(values) - 1):
            circuit.cz(qubit, qubit + 1)
        if len(values) > 2:
            circuit.cz(len(values) - 1, 0)
    return circuit

