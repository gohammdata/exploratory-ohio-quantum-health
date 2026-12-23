from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from ohio_quantum_health.infrastructure.csv_repository import read_observations


class CsvRepositoryTests(TestCase):
    def test_reads_valid_contract(self) -> None:
        content = (
            "site_id,county,pathogen,sampled_at,concentration_gc_l,flow_mgd,"
            "population_served,detected\n"
            "OH-001,Franklin,influenza_a,2026-01-01T12:00:00Z,1200,10.5,100000,true\n"
        )
        with TemporaryDirectory() as directory:
            path = Path(directory) / "observations.csv"
            path.write_text(content, encoding="utf-8")
            observations = read_observations(path)
        self.assertEqual(len(observations), 1)
        self.assertEqual(observations[0].population_served, 100_000)

