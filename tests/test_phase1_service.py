"""Service wiring for Phase 1: role translation and cited ranking."""

from cpn.lmi.models import DemandFigure
from cpn.lmi.provenance import citation
from cpn.lmi.service import rank_occupations, translate_military_role
from cpn.lmi.store import DataStore, load_store


def _ashe_row(soc, annual):
    return {
        "soc_code": soc,
        "gross_weekly_median": str(annual // 52),
        "gross_weekly_mean": str(annual // 52),
        "gross_annual_median": str(annual),
        "gross_annual_mean": str(annual),
        "annual_median_cv": "3.0",
        "reliability": "precise",
    }


def _proj_row(soc, pct):
    return {
        "soc_code": soc,
        "base_year": "2021",
        "base_employment": "1000",
        "end_year": "2035",
        "end_employment": "1100",
        "net_change": "100",
        "pct_change": str(pct),
        "direction": "growing",
    }


def make_store():
    return DataStore(
        soc_records=[],
        soc_by_code={
            "A": {"soc_code": "A", "title": "Occ A", "nomis_value": "10"},
            "B": {"soc_code": "B", "title": "Occ B", "nomis_value": "20"},
        },
        ashe={"A": _ashe_row("A", 40000), "B": _ashe_row("B", 30000)},
        projections={"A": _proj_row("A", 15.0), "B": _proj_row("B", -5.0)},
        esco={},
        military_seed=[],
    )


async def _demand_ok(nomis_value):
    emp = 200000 if nomis_value == "10" else 50000
    return DemandFigure(
        employment=emp,
        period="P",
        status="Normal Value",
        citation=citation("ons_nomis_aps", as_of="P"),
    )


async def _demand_raise(nomis_value):
    raise RuntimeError("nomis down")


def test_translate_military_role_uses_real_seed():
    store = load_store()
    res = translate_military_role("REME vehicle mechanic", store)
    assert "vehicle_mechanic" in res.matched_trades
    assert "5231" in [c.soc_code for c in res.candidates]
    assert "determination" in res.note.lower()


async def test_rank_occupations_returns_cited_shortlist():
    store = make_store()
    res = await rank_occupations(["A", "B"], store, demand_fetcher=_demand_ok)
    assert [r.soc_code for r in res.ranked] == ["A", "B"]
    top = res.ranked[0]
    sources = {c.source for c in top.citations}
    assert any("ASHE" in s for s in sources)
    assert any("Annual Population Survey" in s for s in sources)
    assert any("Department for Education" in s for s in sources)
    assert top.inputs["pay"] == 40000


async def test_rank_occupations_isolates_demand_failure():
    store = make_store()
    res = await rank_occupations(["A", "B"], store, demand_fetcher=_demand_raise)
    top = res.ranked[0]
    assert top.inputs["employment"] is None  # demand dropped
    assert top.inputs["pay"] == 40000  # pay and growth still used
    assert res.ranked  # no exception, still ranked
