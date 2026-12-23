"""Core domain types with no dependency on Qiskit or data-frame libraries."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from math import isfinite


class ValidationError(ValueError):
    """Raised when an observation violates the public data contract."""


@dataclass(frozen=True, slots=True)
class WastewaterObservation:
    site_id: str
    county: str
    pathogen: str
    sampled_at: datetime
    concentration_gc_l: float
    flow_mgd: float
    population_served: int
    detected: bool

    def __post_init__(self) -> None:
        if not self.site_id.strip() or not self.county.strip() or not self.pathogen.strip():
            raise ValidationError("site_id, county, and pathogen are required")
        if self.sampled_at.tzinfo is None:
            raise ValidationError("sampled_at must include a timezone")
        if not isfinite(self.concentration_gc_l) or self.concentration_gc_l < 0:
            raise ValidationError("concentration_gc_l must be finite and non-negative")
        if not isfinite(self.flow_mgd) or self.flow_mgd <= 0:
            raise ValidationError("flow_mgd must be finite and positive")
        if self.population_served <= 0:
            raise ValidationError("population_served must be positive")

    @classmethod
    def now_for_testing(cls, **values: object) -> WastewaterObservation:
        defaults: dict[str, object] = {
            "site_id": "TEST-001",
            "county": "Franklin",
            "pathogen": "synthetic_pathogen",
            "sampled_at": datetime.now(UTC),
            "concentration_gc_l": 1_000.0,
            "flow_mgd": 10.0,
            "population_served": 100_000,
            "detected": True,
        }
        defaults.update(values)
        return cls(**defaults)  # type: ignore[arg-type]


@dataclass(frozen=True, slots=True)
class FeatureVector:
    site_id: str
    pathogen: str
    as_of: datetime
    values: tuple[float, ...]

    def __post_init__(self) -> None:
        if not self.values or any(not isfinite(value) for value in self.values):
            raise ValidationError("feature values must be non-empty and finite")


class RiskLevel(StrEnum):
    LOW = "low"
    WATCH = "watch"
    WARNING = "warning"
    CRITICAL = "critical"


@dataclass(frozen=True, slots=True)
class OutbreakRisk:
    site_id: str
    pathogen: str
    as_of: datetime
    probability: float
    level: RiskLevel
    model_version: str

    def __post_init__(self) -> None:
        if not 0 <= self.probability <= 1:
            raise ValidationError("probability must be between zero and one")

