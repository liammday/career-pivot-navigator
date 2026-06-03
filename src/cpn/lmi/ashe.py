"""Pay figures from the shipped ONS ASHE table (data/ashe_pay.csv).

Pure lookups over an in-memory table keyed by SOC code. A suppressed or missing
four-digit unit group falls back once to its three-digit parent, flagged so the
caller can say so.
"""

from __future__ import annotations

from cpn.lmi.models import PayFigure
from cpn.lmi.provenance import citation

ASHE_AS_OF = "2021 (provisional)"
ASHE_URL = (
    "https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/"
    "earningsandworkinghours/datasets/earningsandhoursworkedallemployeesashetable14"
)


def _int(value: str | None) -> int | None:
    value = (value or "").strip()
    return int(value) if value else None


def build_pay(row: dict[str, str]) -> PayFigure:
    """Map a CSV row to a PayFigure. Blank cells become None (suppressed)."""
    return PayFigure(
        gross_weekly_median=_int(row.get("gross_weekly_median")),
        gross_weekly_mean=_int(row.get("gross_weekly_mean")),
        gross_annual_median=_int(row.get("gross_annual_median")),
        gross_annual_mean=_int(row.get("gross_annual_mean")),
        reliability=row.get("reliability", "unknown"),
        citation=citation("ons_ashe", as_of=ASHE_AS_OF, url=ASHE_URL),
    )


def _usable(pay: PayFigure) -> bool:
    return any(
        v is not None
        for v in (
            pay.gross_annual_median,
            pay.gross_annual_mean,
            pay.gross_weekly_median,
            pay.gross_weekly_mean,
        )
    )


def lookup_pay(
    table: dict[str, dict[str, str]], soc: str
) -> tuple[PayFigure | None, str | None, bool]:
    """Return (pay, used_soc, fell_back).

    Tries the given SOC; if absent or fully suppressed and the code is
    four-digit, falls back once to its three-digit parent.
    """
    if soc in table:
        pay = build_pay(table[soc])
        if _usable(pay):
            return pay, soc, False
    if len(soc) == 4:
        parent = soc[:3]
        if parent in table:
            pay = build_pay(table[parent])
            if _usable(pay):
                return pay, parent, True
    return None, None, False
