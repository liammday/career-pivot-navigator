#!/usr/bin/env python3
"""Build data/esco_crosswalk.csv: a curated SOC2020 -> ESCO occupation map.

For v0 we hand-curate a small seed of common civilian-destination occupations
for UK service leavers. Each SOC2020 unit group is mapped to one best-fit ESCO
occupation (resolved and verified against the live, keyless ESCO API). The
runtime fetches that occupation's skills live; this file only stores the stable
mapping (SOC -> ESCO URI), plus the ESCO title and ISCO-08 group for
transparency.

ESCO data is licensed CC BY 4.0 (European Commission). Expand the seed in v1.

Usage:
    uv run python scripts/build_esco_crosswalk.py
"""

from __future__ import annotations

import csv
import json
import urllib.parse
import urllib.request
from pathlib import Path

ESCO_API = "https://ec.europa.eu/esco/api"
OUT = Path("src/cpn/lmi/data/esco_crosswalk.csv")

# (SOC2020 unit-group code, ESCO search term). SOC codes verified against
# data/soc2020.csv; ESCO terms chosen to hit ESCO's preferred labels.
SEED: list[tuple[str, str]] = [
    ("2134", "software developer"),
    ("2137", "computer network engineer"),
    ("2131", "ICT project manager"),
    ("2231", "midwife"),
    ("2233", "specialist nurse"),
    ("3113", "mechanical engineering technician"),
    ("5213", "welder"),
    ("5223", "industrial machinery mechanic"),
    ("5231", "motor vehicle mechanic"),
    ("5234", "aircraft maintenance technician"),
    ("5241", "electrician"),
    ("5242", "telecommunications technician"),
    ("5315", "plumber"),
    ("5316", "carpenter"),
    ("8211", "truck driver"),
    ("9231", "security guard"),
]


def _get(path: str, **params) -> dict:
    url = f"{ESCO_API}{path}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)


def _search_occupation(term: str) -> dict | None:
    res = _get("/search", text=term, language="en", type="occupation", limit=1, full="true")
    items = (res.get("_embedded", {}) or {}).get("results") or res.get("results") or []
    return items[0] if items else None


def _skill_counts(uri: str) -> tuple[int, int]:
    occ = _get("/resource/occupation", uri=uri, language="en")
    links = occ.get("_links", {})
    return len(links.get("hasEssentialSkill", [])), len(links.get("hasOptionalSkill", []))


def main() -> None:
    rows = []
    print(f"{'SOC':5} {'ESCO title':32} {'ISCO':8} {'ess':>3} {'opt':>3}")
    for soc, term in SEED:
        occ = _search_occupation(term)
        if not occ:
            print(f"{soc:5} !! no ESCO match for {term!r}")
            continue
        uri = occ.get("uri") or occ["_links"]["self"]["href"]
        title = occ.get("title", term)
        code = str(occ.get("code", ""))
        isco = code.split(".", 1)[0]  # leading segment is the ISCO-08 group
        ess, opt = _skill_counts(uri)
        print(f"{soc:5} {title:32.32} {isco:8} {ess:3d} {opt:3d}")
        rows.append(
            {
                "soc_code": soc,
                "esco_uri": uri,
                "esco_title": title,
                "isco_group": isco,
            }
        )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["soc_code", "esco_uri", "esco_title", "isco_group"])
        w.writeheader()
        w.writerows(rows)
    print(f"\nwrote {OUT} ({len(rows)} mappings)")


if __name__ == "__main__":
    main()
