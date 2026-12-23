"""Deterministic synthetic surveillance data for demos, never production training."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from math import exp

from ohio_quantum_health.domain.models import WastewaterObservation


def generate_site_history(
    site_id: str,
    county: str,
    growth_rate: float,
    days: int = 28,
) -> list[WastewaterObservation]:
    start = datetime(2026, 1, 1, tzinfo=UTC)
    return [
        WastewaterObservation(
            site_id=site_id,
            county=county,
            pathogen="synthetic_influenza_a",
            sampled_at=start + timedelta(days=index * 3),
            concentration_gc_l=800 * exp(growth_rate * index) * (1 + 0.04 * ((index % 3) - 1)),
            flow_mgd=10 + 0.25 * ((index % 4) - 1.5),
            population_served=150_000,
            detected=True,
        )
        for index in range(days // 3)
    ]

