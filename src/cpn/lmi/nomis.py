"""Employment (demand) from ONS Annual Population Survey via the Nomis API.

Live, keyless. `parse_employment` is pure (tested with synthetic CSV);
`fetch_employment` performs the HTTP request and delegates parsing.
"""

from __future__ import annotations

import csv
import io

import httpx

from cpn.lmi.models import DemandFigure
from cpn.lmi.provenance import citation

NOMIS_BASE = "https://www.nomisweb.co.uk/api/v01"
DATASET = "NM_218_1"  # APS: occupation (SOC2020) by sex by employment type
UK_GEOGRAPHY = "2092957697"
SELECT = "geography_name,date_name,soc2020_full_name,obs_value,obs_status_name"
NOMIS_URL = f"{NOMIS_BASE}/dataset/{DATASET}"
TIMEOUT = 30.0


def parse_employment(csv_text: str) -> DemandFigure | None:
    """Parse a Nomis `.data.csv` response. Returns None if no usable value.

    A figure is usable only when ONS marks it a 'Normal Value' and the value is
    present; suppressed or unreliable estimates are never surfaced as numbers.
    """
    rows = list(csv.DictReader(io.StringIO(csv_text)))
    if not rows:
        return None
    row = rows[0]
    value = (row.get("OBS_VALUE") or "").strip()
    status = (row.get("OBS_STATUS_NAME") or "").strip()
    if not value or status != "Normal Value":
        return None
    period = (row.get("DATE_NAME") or "").strip()
    return DemandFigure(
        employment=int(round(float(value))),
        period=period,
        status=status,
        citation=citation("ons_nomis_aps", as_of=period, url=NOMIS_URL),
    )


async def fetch_employment(nomis_value: int | str) -> DemandFigure | None:
    """Fetch latest UK employment for a SOC group by its internal Nomis value."""
    params = {
        "geography": UK_GEOGRAPHY,
        "date": "latest",
        "c_sex": 0,
        "jtype": 0,
        "ftpt": 0,
        "etype": 0,
        "soc2020_full": nomis_value,
        "measure": 1,
        "measures": 20100,
        "select": SELECT,
    }
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        resp = await client.get(f"{NOMIS_BASE}/dataset/{DATASET}.data.csv", params=params)
        resp.raise_for_status()
        return parse_employment(resp.text)
