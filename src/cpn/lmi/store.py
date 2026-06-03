"""Load the shipped, OGL/CC-BY-derived CSV tables into memory.

The store holds only deterministic, file-backed lookups (SOC, pay, projections,
the ESCO crosswalk). Live figures (employment, skills) are fetched at request
time by the service.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"


@dataclass
class DataStore:
    soc_records: list[dict[str, str]]
    soc_by_code: dict[str, dict[str, str]]
    ashe: dict[str, dict[str, str]]
    projections: dict[str, dict[str, str]]
    esco: dict[str, dict[str, str]]
    military_seed: list[dict[str, str]] = field(default_factory=list)


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _by(rows: list[dict[str, str]], key: str) -> dict[str, dict[str, str]]:
    return {r[key]: r for r in rows}


def load_store(data_dir: Path = DATA_DIR) -> DataStore:
    soc_rows = _rows(data_dir / "soc2020.csv")
    return DataStore(
        soc_records=soc_rows,
        soc_by_code=_by(soc_rows, "soc_code"),
        ashe=_by(_rows(data_dir / "ashe_pay.csv"), "soc_code"),
        projections=_by(_rows(data_dir / "projections.csv"), "soc_code"),
        esco=_by(_rows(data_dir / "esco_crosswalk.csv"), "soc_code"),
        military_seed=_rows(data_dir / "military_seed.csv"),
    )
