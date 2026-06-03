"""Employment projections from the shipped DfE table (data/projections.csv).

Pure lookups keyed by SOC code. Every figure carries the resolution caveat: the
projection only varies at SOC sub-major (2-digit) group level.
"""

from __future__ import annotations

from cpn.lmi.models import ProjectionFigure
from cpn.lmi.provenance import citation

PROJECTION_AS_OF = "base 2021, horizon 2035"
PROJECTION_URL = (
    "https://explore-education-statistics.service.gov.uk/find-statistics/"
    "supply-of-skills-for-jobs-in-science-and-technology"
)
RESOLUTION_NOTE = (
    "This projection varies only at SOC sub-major (2-digit) group level. The "
    "four-digit figure is the sub-major projection shared across its unit "
    "groups, so occupations in the same group show the same trajectory."
)


def build_projection(row: dict[str, str]) -> ProjectionFigure:
    return ProjectionFigure(
        base_year=int(row["base_year"]),
        base_employment=int(row["base_employment"]),
        end_year=int(row["end_year"]),
        end_employment=int(row["end_employment"]),
        net_change=int(row["net_change"]),
        pct_change=float(row["pct_change"]),
        direction=row["direction"],
        resolution_note=RESOLUTION_NOTE,
        citation=citation("dfe_si2035", as_of=PROJECTION_AS_OF, url=PROJECTION_URL),
    )


def lookup_projection(table: dict[str, dict[str, str]], soc: str) -> ProjectionFigure | None:
    row = table.get(soc)
    return build_projection(row) if row else None
