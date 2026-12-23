from datetime import UTC, datetime
from math import exp
from unittest import TestCase

from ohio_quantum_health.application.forecasting import OutbreakForecaster
from ohio_quantum_health.domain.models import FeatureVector, RiskLevel
from ohio_quantum_health.ml.kernel_classifier import KernelMeanClassifier, LabeledExample


class RbfTestKernel:
    name = "test-rbf"

    def evaluate(self, left, right) -> float:
        return exp(-sum((a - b) ** 2 for a, b in zip(left, right, strict=True)))


class ForecastingTests(TestCase):
    def setUp(self) -> None:
        self.classifier = KernelMeanClassifier(RbfTestKernel())
        self.classifier.fit(
            [
                LabeledExample((0.0, 0.0), outbreak=False),
                LabeledExample((0.1, 0.0), outbreak=False),
                LabeledExample((1.0, 1.0), outbreak=True),
                LabeledExample((0.9, 1.0), outbreak=True),
            ]
        )

    def test_rising_signature_has_high_risk(self) -> None:
        vector = FeatureVector("A", "influenza_a", datetime.now(UTC), (1.0, 0.95))
        risk = OutbreakForecaster(self.classifier).forecast(vector)
        self.assertGreater(risk.probability, 0.8)
        self.assertEqual(risk.level, RiskLevel.CRITICAL)

    def test_classifier_requires_both_classes(self) -> None:
        classifier = KernelMeanClassifier(RbfTestKernel())
        with self.assertRaisesRegex(ValueError, "both classes"):
            classifier.fit([LabeledExample((0.0,), outbreak=False)])

