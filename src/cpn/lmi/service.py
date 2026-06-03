"""Assemble a cited occupation profile from the deterministic and live sources.

This is the only place the four data points are brought together. It resolves
the query to a SOC2020 occupation, then gathers pay and projection (shipped
files) and employment and skills (live APIs). Every gap is recorded as a note;
no figure is ever invented to fill one.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable

from cpn.lmi.ashe import lookup_pay
from cpn.lmi.esco import fetch_skills
from cpn.lmi.models import (
    DemandFigure,
    OccupationProfile,
    RankResult,
    SkillsResult,
    TranslationResult,
)
from cpn.lmi.nomis import fetch_employment
from cpn.lmi.projections import lookup_projection
from cpn.lmi.rank import rank
from cpn.lmi.soc import resolve
from cpn.lmi.store import DataStore
from cpn.lmi.taxonomy import translate

GUIDANCE = (
    "This is labour-market guidance, not a determination. It does not decide "
    "eligibility, benefits, entitlements or any legal, medical or financial "
    "question. Use it to inform a decision made by a person or a careers adviser."
)
MIXED_VINTAGE_NOTE = (
    "Figures come from different sources with different reference dates; each "
    "carries its own as-of date in its citation."
)
OPTIONAL_SKILLS_CAP = 25

DemandFetcher = Callable[[str], Awaitable[DemandFigure | None]]
SkillsFetcher = Callable[[str], Awaitable[SkillsResult]]


async def build_occupation_lmi(
    query: str,
    store: DataStore,
    *,
    demand_fetcher: DemandFetcher = fetch_employment,
    skills_fetcher: SkillsFetcher = fetch_skills,
) -> OccupationProfile:
    """Resolve `query` and return a fully cited `OccupationProfile`."""
    res = resolve(store.soc_records, query)
    if res.matched is None:
        return OccupationProfile(
            query=query,
            alternatives=res.alternatives,
            notes=[f"Could not resolve {query!r} to a SOC2020 occupation."],
            guidance=GUIDANCE,
        )

    soc = res.matched.soc_code
    pay, pay_note = _pay(store, soc)
    projection, projection_note = _projection(store, soc)
    demand, demand_note = await _demand(store, soc, demand_fetcher)
    skills, skills_note = await _skills(store, soc, skills_fetcher)

    return OccupationProfile(
        query=query,
        occupation=res.matched,
        matched_from=res.matched_from,
        alternatives=res.alternatives,
        pay=pay,
        pay_note=pay_note,
        demand=demand,
        demand_note=demand_note,
        projection=projection,
        projection_note=projection_note,
        skills=skills,
        skills_note=skills_note,
        notes=[MIXED_VINTAGE_NOTE],
        guidance=GUIDANCE,
    )


def _pay(store: DataStore, soc: str):
    pay, used_soc, fell_back = lookup_pay(store.ashe, soc)
    if pay is None:
        return None, "Pay estimate not available for this occupation (suppressed or out of sample)."
    if fell_back:
        return (
            pay,
            f"Pay shown for the broader 3-digit group {used_soc}; no reliable 4-digit estimate.",
        )
    return pay, None


def _projection(store: DataStore, soc: str):
    projection = lookup_projection(store.projections, soc)
    if projection is None:
        return None, "No 2035 employment projection available for this occupation."
    return projection, None


async def _demand(store: DataStore, soc: str, fetcher: DemandFetcher):
    record = store.soc_by_code.get(soc)
    if not record or not record.get("nomis_value"):
        return None, "No employment series available for this occupation."
    try:
        demand = await fetcher(record["nomis_value"])
    except Exception as e:  # surface, never fabricate
        return None, f"Employment lookup failed ({type(e).__name__}); the data service may be down."
    if demand is None:
        return None, "Employment estimate suppressed or unreliable for this occupation."
    return demand, None


async def _skills(store: DataStore, soc: str, fetcher: SkillsFetcher):
    crosswalk = store.esco.get(soc)
    if crosswalk is None:
        return None, "Skills are not yet mapped for this occupation in the v0 curated seed."
    try:
        skills = await fetcher(crosswalk["esco_uri"])
    except Exception as e:
        return None, f"Skills lookup failed ({type(e).__name__}); the data service may be down."
    note = None
    if len(skills.optional) > OPTIONAL_SKILLS_CAP:
        total = len(skills.optional)
        skills.optional = skills.optional[:OPTIONAL_SKILLS_CAP]
        note = (
            f"Showing {OPTIONAL_SKILLS_CAP} of {total} optional skills; "
            "essential skills shown in full."
        )
    return skills, note


def translate_military_role(query: str, store: DataStore) -> TranslationResult:
    """Map a free-text military role to curated civilian SOC candidates."""
    return translate(store.military_seed, store.soc_by_code, query)


async def rank_occupations(
    soc_codes: list[str],
    store: DataStore,
    *,
    weights: dict[str, float] | None = None,
    demand_fetcher: DemandFetcher = fetch_employment,
) -> RankResult:
    """Rank candidate SOC codes on cited pay, demand and 2035 projection.

    Each candidate is grounded from the same sources as the Phase 0 tool: pay
    and projection from shipped files, employment fetched live. A figure that is
    missing is simply dropped from that candidate's score, never fabricated.
    """
    items = []
    for soc in soc_codes:
        record = store.soc_by_code.get(soc, {})
        citations = []

        pay, _, _ = lookup_pay(store.ashe, soc)
        pay_value = pay.gross_annual_median if pay else None
        if pay_value is not None:
            citations.append(pay.citation)

        projection = lookup_projection(store.projections, soc)
        growth = projection.pct_change if projection else None
        if projection is not None:
            citations.append(projection.citation)

        employment = None
        nomis_value = record.get("nomis_value")
        if nomis_value:
            try:
                demand = await demand_fetcher(nomis_value)
            except Exception:
                demand = None
            if demand is not None:
                employment = demand.employment
                citations.append(demand.citation)

        items.append(
            {
                "soc_code": soc,
                "title": record.get("title", ""),
                "pay": pay_value,
                "employment": employment,
                "growth": growth,
                "citations": citations,
            }
        )
    return rank(items, weights)
