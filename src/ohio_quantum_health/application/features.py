"""Time-series feature engineering for compact quantum inputs."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from math import log1p, pi
from statistics import fmean, pstdev

from ohio_quantum_health.domain.models import FeatureVector, WastewaterObservation

FEATURE_NAMES = (
    "latest_log_concentration",
    "short_term_log_slope",
    "long_term_log_slope",
    "detection_fraction",
    "flow_variability",
    "population_log_scale",
)


def _slope(values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    x_mean = (len(values) - 1) / 2
    y_mean = fmean(values)
    denominator = sum((index - x_mean) ** 2 for index in range(len(values)))
    if denominator == 0:
        return 0.0
    numerator = sum(
        (index - x_mean) * (value - y_mean) for index, value in enumerate(values)
    )
    return numerator / denominator


def _bounded_angle(value: float, scale: float) -> float:
    """Map an unbounded feature smoothly to the angle interval [-pi, pi]."""
    return pi * value / (abs(value) + scale)


def build_feature_vectors(
    observations: Iterable[WastewaterObservation], minimum_history_points: int = 4
) -> list[FeatureVector]:
    grouped: dict[tuple[str, str], list[WastewaterObservation]] = defaultdict(list)
    for observation in observations:
        grouped[(observation.site_id, observation.pathogen)].append(observation)

    vectors: list[FeatureVector] = []
    for (site_id, pathogen), history in grouped.items():
        history.sort(key=lambda item: item.sampled_at)
        if len(history) < minimum_history_points:
            continue

        recent = history[-8:]
        logs = [log1p(item.concentration_gc_l) for item in recent]
        flows = [item.flow_mgd for item in recent]
        flow_mean = fmean(flows)
        raw = (
            logs[-1],
            _slope(logs[-3:]),
            _slope(logs),
            fmean(1.0 if item.detected else 0.0 for item in recent),
            pstdev(flows) / flow_mean if flow_mean else 0.0,
            log1p(recent[-1].population_served),
        )
        scales = (8.0, 0.5, 0.5, 0.5, 0.25, 12.0)
        vectors.append(
            FeatureVector(
                site_id=site_id,
                pathogen=pathogen,
                as_of=recent[-1].sampled_at,
                values=tuple(
                    _bounded_angle(value, scale)
                    for value, scale in zip(raw, scales, strict=True)
                ),
            )
        )
    return vectors

