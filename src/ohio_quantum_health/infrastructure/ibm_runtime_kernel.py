"""IBM Quantum hardware adapter for fidelity-kernel evaluation."""

from __future__ import annotations

from collections.abc import Sequence

from ohio_quantum_health.quantum.feature_map import build_feature_map


class IBMRuntimeQuantumKernel:
    """Evaluate one kernel entry on an IBM QPU through the Sampler primitive.

    This adapter intentionally evaluates one pair at a time. Application code must
    enforce experiment budgets before constructing a full kernel matrix.
    """

    def __init__(self, backend_name: str, shots: int = 4096, repetitions: int = 2) -> None:
        if shots < 100:
            raise ValueError("hardware kernel evaluation requires at least 100 shots")
        self._backend_name = backend_name
        self._shots = shots
        self._repetitions = repetitions

    @property
    def name(self) -> str:
        return f"ibm-runtime-fidelity:{self._backend_name}:shots-{self._shots}"

    def evaluate(self, left: Sequence[float], right: Sequence[float]) -> float:
        from qiskit.transpiler import generate_preset_pass_manager
        from qiskit_ibm_runtime import QiskitRuntimeService
        from qiskit_ibm_runtime.executor_sampler import Sampler

        if len(left) != len(right):
            raise ValueError("feature vectors must have the same dimension")

        overlap = build_feature_map(left, self._repetitions).inverse().compose(
            build_feature_map(right, self._repetitions)
        )
        overlap.measure_all()

        service = QiskitRuntimeService()
        backend = service.backend(self._backend_name)
        pass_manager = generate_preset_pass_manager(optimization_level=3, backend=backend)
        isa_circuit = pass_manager.run(overlap)
        sampler = Sampler(mode=backend)
        result = sampler.run([isa_circuit], shots=self._shots).result()[0]
        counts = result.data.meas.get_int_counts()
        return float(counts.get(0, 0) / self._shots)

