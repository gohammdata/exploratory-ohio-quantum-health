"""Strict CSV ingestion at the system boundary."""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path

from ohio_quantum_health.domain.models import ValidationError, WastewaterObservation

REQUIRED_COLUMNS = {
    "site_id",
    "county",
    "pathogen",
    "sampled_at",
    "concentration_gc_l",
    "flow_mgd",
    "population_served",
    "detected",
}


def _boolean(value: str) -> bool:
    normalized = value.strip().lower()
    if normalized in {"true", "1", "yes", "detected"}:
        return True
    if normalized in {"false", "0", "no", "not_detected"}:
        return False
    raise ValidationError(f"invalid boolean value: {value!r}")


def read_observations(path: Path) -> list[WastewaterObservation]:
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = REQUIRED_COLUMNS - set(reader.fieldnames or ())
        if missing:
            raise ValidationError(f"CSV is missing columns: {', '.join(sorted(missing))}")
        observations = []
        for line_number, row in enumerate(reader, start=2):
            try:
                observations.append(
                    WastewaterObservation(
                        site_id=row["site_id"],
                        county=row["county"],
                        pathogen=row["pathogen"],
                        sampled_at=datetime.fromisoformat(row["sampled_at"].replace("Z", "+00:00")),
                        concentration_gc_l=float(row["concentration_gc_l"]),
                        flow_mgd=float(row["flow_mgd"]),
                        population_served=int(row["population_served"]),
                        detected=_boolean(row["detected"]),
                    )
                )
            except (KeyError, TypeError, ValueError) as error:
                raise ValidationError(f"invalid CSV data on line {line_number}: {error}") from error
    return observations

