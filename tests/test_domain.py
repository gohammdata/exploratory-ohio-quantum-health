from datetime import UTC, datetime
from unittest import TestCase

from ohio_quantum_health.domain.models import ValidationError, WastewaterObservation


class WastewaterObservationTests(TestCase):
    def test_rejects_timezone_naive_timestamp(self) -> None:
        with self.assertRaisesRegex(ValidationError, "timezone"):
            WastewaterObservation.now_for_testing(sampled_at=datetime(2026, 1, 1))

    def test_accepts_valid_observation(self) -> None:
        observation = WastewaterObservation.now_for_testing(
            sampled_at=datetime(2026, 1, 1, tzinfo=UTC)
        )
        self.assertEqual(observation.county, "Franklin")

