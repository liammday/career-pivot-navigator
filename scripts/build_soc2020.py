#!/usr/bin/env python3
"""Derive data/soc2020.csv from the raw Nomis SOC2020 codelist.

Source: Nomis (ONS), codelist for dataset NM_218_1 dimension SOC2020_FULL. This
gives every SOC2020 group (1- to 4-digit) with its title, level, the internal
Nomis "value" used to query the API, and its parent. Open Government Licence v3.0.

Usage:
    uv run python scripts/build_soc2020.py
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

SRC = Path("data/raw/nomis_nm218_soc2020_codelist.json")
OUT = Path("src/cpn/lmi/data/soc2020.csv")


def _find_codes(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k.lower() in ("code", "codes") and isinstance(v, list):
                return v
            found = _find_codes(v)
            if found:
                return found
    elif isinstance(obj, list):
        for v in obj:
            found = _find_codes(v)
            if found:
                return found
    return None


def _annotations(code: dict) -> dict:
    items = code.get("annotations", {}).get("annotation", [])
    return {a.get("annotationtitle"): a.get("annotationtext") for a in items}


def main() -> None:
    codes = _find_codes(json.loads(SRC.read_text()))
    rows = []
    for c in codes:
        desc = (c.get("description") or {}).get("value", "")
        soc, title = (desc.split(" : ", 1) + [""])[:2] if " : " in desc else ("", desc)
        ann = _annotations(c)
        rows.append(
            {
                "soc_code": soc.strip(),
                "title": title.strip(),
                "level": ann.get("Level"),
                "type": ann.get("TypeName", ""),
                "nomis_value": c.get("value"),
                "parent_nomis_value": c.get("parentcode"),
            }
        )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["soc_code", "title", "level", "type", "nomis_value", "parent_nomis_value"],
        )
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {OUT} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
