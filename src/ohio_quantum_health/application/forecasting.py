"""Use case that translates feature vectors into public-health risk records."""

from __future__ import annotations

from ohio_quantum_health.domain.models import FeatureVector, OutbreakRisk, RiskLevel
from ohio_quantum_health.ml.kernel_classifier import KernelMeanClassifier


class OutbreakForecaster:
    def __init__(
        self,
        classifier: KernelMeanClassifier,
        watch_threshold: float = 0.40,
        warning_threshold: float = 0.65,
        critical_threshold: float = 0.85,
    ) -> None:
        thresholds = (watch_threshold, warning_threshold, critical_threshold)
        if not (0 <= watch_threshold < warning_threshold < critical_threshold <= 1):
            raise ValueError("risk thresholds must be strictly increasing within [0, 1]")
        self._classifier = classifier
        self._thresholds = thresholds

    def forecast(self, vector: FeatureVector) -> OutbreakRisk:
        probability = self._classifier.predict_probability(vector.values)
        watch, warning, critical = self._thresholds
        if probability >= critical:
            level = RiskLevel.CRITICAL
        elif probability >= warning:
            level = RiskLevel.WARNING
        elif probability >= watch:
            level = RiskLevel.WATCH
        else:
            level = RiskLevel.LOW
        return OutbreakRisk(
            site_id=vector.site_id,
            pathogen=vector.pathogen,
            as_of=vector.as_of,
            probability=probability,
            level=level,
            model_version=self._classifier.model_version,
        )

