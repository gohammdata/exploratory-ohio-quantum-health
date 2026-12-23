"""Command-line interface for safe local experiments."""

from __future__ import annotations

import argparse

from ohio_quantum_health.application.features import build_feature_vectors
from ohio_quantum_health.application.forecasting import OutbreakForecaster
from ohio_quantum_health.ml.kernel_classifier import KernelMeanClassifier, LabeledExample
from ohio_quantum_health.quantum.statevector_kernel import StatevectorQuantumKernel
from ohio_quantum_health.synthetic import generate_site_history


def _demo() -> int:
    stable = build_feature_vectors(generate_site_history("DEMO-STABLE", "Franklin", -0.01))[0]
    rising = build_feature_vectors(generate_site_history("DEMO-RISING", "Cuyahoga", 0.22))[0]
    target = build_feature_vectors(generate_site_history("DEMO-TARGET", "Hamilton", 0.16))[0]

    classifier = KernelMeanClassifier(StatevectorQuantumKernel(repetitions=2))
    classifier.fit(
        [
            LabeledExample(stable.values, outbreak=False),
            LabeledExample(tuple(value * 0.92 for value in stable.values), outbreak=False),
            LabeledExample(rising.values, outbreak=True),
            LabeledExample(tuple(value * 0.97 for value in rising.values), outbreak=True),
        ]
    )
    risk = OutbreakForecaster(classifier).forecast(target)
    print("Ohio Quantum Health — synthetic research demo")
    print(f"Site:        {risk.site_id}")
    print(f"Pathogen:    {risk.pathogen}")
    print(f"Risk:        {risk.level.value.upper()}")
    print(f"Probability: {risk.probability:.1%}")
    print(f"Model:       {risk.model_version}")
    print("Not for clinical or operational public-health use.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Hybrid quantum wastewater outbreak forecasting")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("demo", help="run a synthetic local Qiskit experiment")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if args.command == "demo":
        return _demo()
    raise AssertionError(f"unhandled command: {args.command}")


if __name__ == "__main__":
    raise SystemExit(main())

