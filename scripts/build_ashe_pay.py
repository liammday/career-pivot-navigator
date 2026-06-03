#!/usr/bin/env python3
"""Derive data/ashe_pay.csv from the raw ONS ASHE Table 14 spreadsheets.

Source: ONS, Annual Survey of Hours and Earnings (ASHE), Table 14 (earnings by
four-digit SOC 2020 occupation), 2021 provisional edition. Open Government
Licence v3.0. Run once at build time; the runtime reads only the derived CSV.

Re-fetch the raw source with:
    scripts/fetch_raw_sources.sh

Usage:
    uv run python scripts/build_ashe_pay.py
"""

from __future__ import annotations

import csv
import glob
from pathlib import Path

import xlrd

RAW_DIR = Path("data/raw/ashe14")
OUT = Path("src/cpn/lmi/data/ashe_pay.csv")
SHEET = "All"  # all employees
# Header row index (0-based) and column layout, confirmed by inspection.
HEADER_ROW = 4
COL_DESC, COL_CODE, COL_MEDIAN, COL_MEAN = 0, 1, 3, 5


def _one(pattern: str):
    matches = glob.glob(str(RAW_DIR / pattern))
    if not matches:
        raise FileNotFoundError(f"No raw ASHE file matches {pattern!r} in {RAW_DIR}")
    return matches[0]


def _num(cell) -> float | None:
    """Return a numeric cell value, or None for suppressed ('x') / blank cells."""
    if isinstance(cell, (int, float)) and cell != "":
        return float(cell)
    return None


def _code(cell) -> str | None:
    """SOC code as a string; ASHE stores it as a number (1111.0 -> '1111')."""
    if isinstance(cell, (int, float)) and cell != "":
        return str(int(cell))
    text = str(cell).strip()
    return text or None


def _read_table(path: str, want: str) -> dict[str, dict[str, float | None]]:
    """Read a Table 14 sheet, returning {soc_code: {median, mean}} for `want`."""
    sheet = xlrd.open_workbook(path).sheet_by_name(SHEET)
    out: dict[str, dict[str, float | None]] = {}
    for r in range(HEADER_ROW + 1, sheet.nrows):
        code = _code(sheet.cell_value(r, COL_CODE))
        if not code:
            continue  # the "All employees" total row has no code
        out[code] = {
            f"{want}_median": _num(sheet.cell_value(r, COL_MEDIAN)),
            f"{want}_mean": _num(sheet.cell_value(r, COL_MEAN)),
        }
    return out


def main() -> None:
    weekly = _read_table(_one("*14.1a*Weekly pay - Gross*.xls"), "weekly")
    annual = _read_table(_one("*14.7a*Annual pay - Gross*.xls"), "annual")
    annual_cv = _read_table(_one("*14.7b*Annual pay - Gross*CV*.xls"), "annual")

    codes = sorted(set(weekly) | set(annual), key=lambda c: (len(c), c))
    rows = []
    for code in codes:
        w, a = weekly.get(code, {}), annual.get(code, {})
        # CV of the median estimate (reliability); the 'b' files hold CV in the
        # same Median column position.
        cv = annual_cv.get(code, {}).get("annual_median")
        rows.append(
            {
                "soc_code": code,
                "gross_weekly_median": _i(w.get("weekly_median")),
                "gross_weekly_mean": _i(w.get("weekly_mean")),
                "gross_annual_median": _i(a.get("annual_median")),
                "gross_annual_mean": _i(a.get("annual_mean")),
                "annual_median_cv": cv if cv is not None else "",
                "reliability": _reliability(cv),
            }
        )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {OUT} ({len(rows)} SOC codes)")


def _i(v: float | None) -> str:
    """Whole pounds as a string; empty for suppressed values."""
    return "" if v is None else str(int(round(v)))


def _reliability(cv: float | None) -> str:
    """ONS coefficient-of-variation reliability bands."""
    if cv is None:
        return "suppressed"
    if cv <= 5:
        return "precise"
    if cv <= 10:
        return "reasonable"
    if cv <= 20:
        return "use with caution"
    return "unreliable"


if __name__ == "__main__":
    main()
