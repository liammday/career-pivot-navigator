#!/usr/bin/env python3
"""Derive data/projections.csv from the raw DfE employment-projection CSV.

Source: Department for Education, "Labour market and skills projections:
employment by occupation" (the Skills Imperative 2035 series, the successor to
Working Futures), via Explore Education Statistics. Open Government Licence v3.0.

Important caveat baked into provenance: the projection only varies at SOC
sub-major (2-digit) group level. The 4-digit unit-group figures are the 2-digit
projection disaggregated by a fixed base-year share, so every unit group within
a sub-major group shares the same growth trajectory. The runtime surfaces this.

Usage:
    uv run python scripts/build_projections.py
"""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

SRC = Path("data/raw/dfe_si2035_employment_by_occupation.csv")
OUT = Path("src/cpn/lmi/data/projections.csv")


def _soc(occupation_name: str) -> str | None:
    """'2231 - Midwifery nurses SOC2020' -> '2231'."""
    token = occupation_name.split(" - ", 1)[0].strip()
    return token if token.isdigit() else None


def _direction(pct: float) -> str:
    if pct >= 2.0:
        return "growing"
    if pct <= -2.0:
        return "declining"
    return "broadly stable"


def main() -> None:
    series: dict[str, dict[int, float]] = defaultdict(dict)
    with SRC.open(newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if row.get("geographic_level") != "National":
                continue
            soc = _soc(row["occupation_name"])
            if not soc:
                continue
            series[soc][int(row["time_period"])] = float(row["jobs"])

    rows = []
    for soc in sorted(series):
        years = series[soc]
        base_year, end_year = min(years), max(years)
        base, end = years[base_year], years[end_year]
        net = end - base
        pct = (net / base * 100.0) if base else 0.0
        rows.append(
            {
                "soc_code": soc,
                "base_year": base_year,
                "base_employment": round(base),
                "end_year": end_year,
                "end_employment": round(end),
                "net_change": round(net),
                "pct_change": round(pct, 1),
                "direction": _direction(pct),
            }
        )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {OUT} ({len(rows)} SOC codes, {base_year}-{end_year})")


if __name__ == "__main__":
    main()
