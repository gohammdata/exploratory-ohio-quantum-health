from unittest import TestCase

from ohio_quantum_health.application.features import FEATURE_NAMES, build_feature_vectors
from ohio_quantum_health.synthetic import generate_site_history


class FeatureEngineeringTests(TestCase):
    def test_builds_six_bounded_features(self) -> None:
        vectors = build_feature_vectors(generate_site_history("A", "Franklin", 0.1))
        self.assertEqual(len(vectors), 1)
        self.assertEqual(len(vectors[0].values), len(FEATURE_NAMES))
        self.assertTrue(all(-3.142 <= value <= 3.142 for value in vectors[0].values))

    def test_skips_insufficient_history(self) -> None:
        observations = generate_site_history("A", "Franklin", 0.1, days=9)
        self.assertEqual(build_feature_vectors(observations), [])

