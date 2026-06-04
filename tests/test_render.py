"""The plan renderer produces self-contained, cited, escaped HTML (pure)."""

from cpn.lmi.models import (
    CitedValue,
    RecommendedOccupation,
    ShortlistItem,
    SkillsGap,
    TransitionPlan,
)
from cpn.lmi.render import render_plan

PAY = CitedValue(value="£37,342/yr median", source="ONS ASHE", as_of="2021 provisional")
EMP = CitedValue(value="88,100", source="ONS APS via Nomis", as_of="Jan 2025-Dec 2025")
OUT = CitedValue(value="growing, +23.8%", source="DfE Skills Imperative 2035", as_of="to 2035")

PLAN = TransitionPlan(
    subject="your",
    from_role="REME vehicle mechanic",
    profile_summary="Sergeant, 12 years. <b>NW</b> based.",  # contains HTML to test escaping
    assumptions=["Pay is the priority."],
    shortlist=[
        ShortlistItem(
            soc_code="1241",
            title="Managers in transport and distribution",
            fit="stretch",
            rationale="Best paid and growing.",
            pay=PAY,
            employment=EMP,
            outlook=OUT,
        )
    ],
    recommended=RecommendedOccupation(
        soc_code="1241",
        title="Managers in transport and distribution",
        summary="A stretch but best paid.",
        pay=PAY,
        employment=EMP,
        outlook=OUT,
        skills_gap=SkillsGap(
            have=["manage staff"], partial=["track shipments"], build=["statistical forecasting"]
        ),
        routes=["CTP resettlement", "National Careers Service course finder"],
    ),
    caveats=["Pay is 2021 vintage."],
    support=["Veterans' Gateway 0808 802 1212", "Samaritans 116 123"],
    generated_on="2026-06-03",
)


def test_render_returns_self_contained_inert_html():
    out = render_plan(PLAN).lower()
    assert out.startswith("<!doctype html")
    # No scripts, no external resource loads, no callbacks: the artifact is inert.
    for forbidden in ("<script", "src=", 'href="http', "callmcptool", "fetch(", "@import"):
        assert forbidden not in out, forbidden


def test_render_includes_recommended_and_cited_figures():
    out = render_plan(PLAN)
    assert "Managers in transport and distribution" in out
    assert "£37,342/yr median" in out
    assert "ONS ASHE" in out
    assert "2021 provisional" in out


def test_render_shows_guidance_not_determination_banner():
    out = render_plan(PLAN).lower()
    assert "guidance" in out
    assert "determination" in out


def test_render_escapes_user_supplied_text():
    out = render_plan(PLAN)
    assert "<b>NW</b>" not in out
    assert "&lt;b&gt;NW&lt;/b&gt;" in out


def test_render_includes_gap_support_and_generated_date():
    out = render_plan(PLAN)
    assert "statistical forecasting" in out
    assert "Veterans" in out and "0808 802 1212" in out  # apostrophe is entity-escaped
    assert "2026-06-03" in out
