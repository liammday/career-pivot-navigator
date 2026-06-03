"""Orchestration: resolve a query and assemble a cited occupation profile.

Uses an injected in-memory store and fake async fetchers, so these are pure unit
tests with no network. Live integration is covered by the marked live tests.
"""

import pytest

from cpn.lmi.models import DemandFigure, Skill, SkillsResult
from cpn.lmi.provenance import citation
from cpn.lmi.service import build_occupation_lmi
from cpn.lmi.store import DataStore

pytestmark = pytest.mark.asyncio

PAY_ROW = {
    "soc_code": "2231",
    "gross_weekly_median": "577",
    "gross_weekly_mean": "571",
    "gross_annual_median": "29638",
    "gross_annual_mean": "29128",
    "annual_median_cv": "4.0",
    "reliability": "precise",
}
PROJ_ROW = {
    "soc_code": "2231",
    "base_year": "2021",
    "base_employment": "42535",
    "end_year": "2035",
    "end_employment": "48823",
    "net_change": "6288",
    "pct_change": "14.8",
    "direction": "growing",
}
SOC_RECORDS = [
    {"soc_code": "2231", "title": "Midwifery nurses", "level": "4"},
    {"soc_code": "223", "title": "Nursing Professionals", "level": "3"},
    {"soc_code": "5999", "title": "Unmapped trade", "level": "4"},
]
SOC_BY_CODE = {
    "2231": {"soc_code": "2231", "nomis_value": "80"},
    "223": {"soc_code": "223", "nomis_value": "10020"},
    "5999": {"soc_code": "5999", "nomis_value": "999"},
}
ESCO = {
    "2231": {
        "soc_code": "2231",
        "esco_uri": "uri-midwife",
        "esco_title": "midwife",
        "isco_group": "2222",
    }
}


def make_store(ashe):
    return DataStore(
        soc_records=SOC_RECORDS,
        soc_by_code=SOC_BY_CODE,
        ashe=ashe,
        projections={"2231": PROJ_ROW},
        esco=ESCO,
    )


async def fake_demand_ok(nomis_value):
    return DemandFigure(
        employment=37600,
        period="Jan 2025-Dec 2025",
        status="Normal Value",
        citation=citation("ons_nomis_aps", as_of="Jan 2025-Dec 2025"),
    )


async def fake_demand_raise(nomis_value):
    raise RuntimeError("nomis unavailable")


async def fake_skills_ok(uri):
    return SkillsResult(
        occupation_title="midwife",
        essential=[Skill(name="patient care", type="skill", essential=True)],
        optional=[Skill(name="record keeping", type="skill", essential=False)],
        citation=citation("esco", as_of="ESCO v1.2"),
    )


async def test_full_profile_populates_all_four_data_points():
    store = make_store({"2231": PAY_ROW})
    p = await build_occupation_lmi(
        "2231", store, demand_fetcher=fake_demand_ok, skills_fetcher=fake_skills_ok
    )
    assert p.occupation.soc_code == "2231"
    assert p.matched_from == "soc_code"
    assert p.pay.gross_annual_median == 29638
    assert p.demand.employment == 37600
    assert p.projection.end_employment == 48823
    assert p.skills.occupation_title == "midwife"
    assert "guidance" in p.guidance.lower()
    assert "determination" in p.guidance.lower()


async def test_skills_absent_from_crosswalk_is_noted_not_fabricated():
    store = make_store({"2231": PAY_ROW})
    p = await build_occupation_lmi(
        "5999", store, demand_fetcher=fake_demand_ok, skills_fetcher=fake_skills_ok
    )
    assert p.skills is None
    assert p.skills_note and "map" in p.skills_note.lower()
    # other sections behave: pay and projection absent for 5999, each noted
    assert p.pay is None and p.pay_note
    assert p.projection is None and p.projection_note


async def test_demand_fetch_failure_is_noted_not_raised():
    store = make_store({"2231": PAY_ROW})
    p = await build_occupation_lmi(
        "2231", store, demand_fetcher=fake_demand_raise, skills_fetcher=fake_skills_ok
    )
    assert p.demand is None
    assert p.demand_note
    assert p.pay is not None  # the failure is isolated to demand


async def test_pay_parent_fallback_is_noted():
    store = make_store({"223": dict(PAY_ROW, soc_code="223")})  # 2231 absent from ASHE
    p = await build_occupation_lmi(
        "2231", store, demand_fetcher=fake_demand_ok, skills_fetcher=fake_skills_ok
    )
    assert p.pay is not None
    assert p.pay_note and "223" in p.pay_note


async def test_unresolved_query_returns_no_occupation_with_note():
    store = make_store({"2231": PAY_ROW})
    p = await build_occupation_lmi(
        "nonsense-xyz", store, demand_fetcher=fake_demand_ok, skills_fetcher=fake_skills_ok
    )
    assert p.occupation is None
    assert p.matched_from is None
    assert p.notes
