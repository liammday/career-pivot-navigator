"""Source citations.

Every labour-market figure the server returns carries a `Citation`. The static
parts of each source (name, licence, attribution string) live in `SOURCES`; the
per-figure parts (as-of date, optional URL) are supplied at call time.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

# Static provenance per source. Keep in step with data/PROVENANCE.md.
SOURCES: dict[str, dict[str, str]] = {
    "ons_ashe": {
        "source": "Office for National Statistics (ASHE)",
        "licence": "Open Government Licence v3.0",
        "attribution": "Source: Office for National Statistics",
    },
    "ons_nomis_aps": {
        "source": "Office for National Statistics (Annual Population Survey, via Nomis)",
        "licence": "Open Government Licence v3.0",
        "attribution": "Source: Office for National Statistics",
    },
    "dfe_si2035": {
        "source": "Department for Education (Skills Imperative 2035 projections)",
        "licence": "Open Government Licence v3.0",
        "attribution": (
            "Contains public sector information licensed under the Open Government Licence v3.0"
        ),
    },
    "esco": {
        "source": "ESCO (European Commission)",
        "licence": "CC BY 4.0",
        "attribution": "© European Union, ESCO, CC BY 4.0",
    },
}


class Citation(BaseModel):
    """Where a single figure came from."""

    source: str = Field(description="Human-readable source name")
    licence: str = Field(description="Licence the data is reused under")
    attribution: str = Field(description="Attribution string to display")
    as_of: str = Field(description="Vintage or reference period of this figure")
    url: str | None = Field(default=None, description="Source URL or API endpoint")
    note: str | None = Field(default=None, description="Optional caveat about this figure")


def citation(
    source_key: str, as_of: str, url: str | None = None, note: str | None = None
) -> Citation:
    """Build a `Citation` for a known source, filling licence and attribution.

    Raises KeyError if `source_key` is not in `SOURCES`, so an un-sourced figure
    can never be emitted by mistake.
    """
    meta = SOURCES[source_key]
    return Citation(
        source=meta["source"],
        licence=meta["licence"],
        attribution=meta["attribution"],
        as_of=as_of,
        url=url,
        note=note,
    )
