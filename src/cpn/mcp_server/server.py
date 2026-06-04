"""Career Pivot Navigator MCP server.

Exposes the deterministic labour-market data layer as MCP tools. No language
model lives here: every figure is looked up or fetched from an open, cited
source, never generated. Reasoning (profile parsing, role translation, plan
prose) happens in the user's own Claude, guided by the Skill.
"""

from __future__ import annotations

from html import escape

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, ConfigDict, Field

from cpn.lmi.models import OccupationProfile, RankResult, TransitionPlan, TranslationResult
from cpn.lmi.render import render_plan
from cpn.lmi.service import (
    GUIDANCE,
    build_occupation_lmi,
    rank_occupations,
    translate_military_role,
)
from cpn.lmi.store import load_store

mcp = FastMCP("cpn_mcp")

# Load the shipped tables once; live figures are fetched per request.
_STORE = load_store()


class OccupationQuery(BaseModel):
    """Input for the occupation labour-market lookup."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    query: str = Field(
        ...,
        description=(
            "A SOC2020 code (e.g. '2231') or a free-text occupation title "
            "(e.g. 'electrician', 'software developer'). Titles are resolved to "
            "the closest SOC2020 unit group, with alternatives returned."
        ),
        min_length=1,
        max_length=120,
    )


@mcp.tool(
    name="cpn_get_occupation_lmi",
    annotations={
        "title": "Get cited labour-market information for an occupation",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True,  # fetches live ONS (Nomis) and ESCO data
    },
)
async def cpn_get_occupation_lmi(params: OccupationQuery) -> OccupationProfile:
    """Return cited pay, demand, 2035 projection and skills for one UK occupation.

    Resolves a SOC2020 code or occupation title, then grounds four data points,
    each carrying its own source citation and as-of date:
      - pay: gross weekly and annual median/mean (ONS ASHE, OGL v3.0)
      - demand: current UK employment level (ONS APS via Nomis, OGL v3.0)
      - projection: employment to 2035 and direction (DfE Skills Imperative 2035,
        OGL v3.0; varies only at 2-digit SOC sub-major group level)
      - skills: essential and optional skills (ESCO, CC BY 4.0; v0 curated seed)

    Any data point that cannot be grounded is returned as null with a note
    explaining why; figures are never fabricated. Output is guidance, not a
    determination.

    Args:
        params (OccupationQuery): contains:
            - query (str): SOC2020 code (e.g. '2231') or title (e.g. 'plumber').

    Returns:
        OccupationProfile: structured result with these fields:
            - query (str), occupation (OccupationMatch|null), matched_from
              ('soc_code'|'title'|null), alternatives (list[OccupationMatch])
            - pay (PayFigure|null) + pay_note (str|null)
            - demand (DemandFigure|null) + demand_note (str|null)
            - projection (ProjectionFigure|null) + projection_note (str|null)
            - skills (SkillsResult|null) + skills_note (str|null)
            - notes (list[str]), guidance (str)
        Each figure embeds a citation (source, licence, attribution, as_of).

    Examples:
        - "What does an electrician earn and is it growing?" -> query="electrician"
        - "Labour-market data for SOC 2231" -> query="2231"
        - Ambiguous title -> matched is the best fit; alternatives lists the rest.
    """
    try:
        return await build_occupation_lmi(params.query, _STORE)
    except Exception as e:  # never surface a raw stack trace to the client
        return OccupationProfile(
            query=params.query,
            notes=[f"The lookup failed unexpectedly ({type(e).__name__}). Please try again."],
            guidance=GUIDANCE,
        )


class MilitaryRoleQuery(BaseModel):
    """Input for the military-role translation."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    role: str = Field(
        ...,
        description=(
            "A free-text UK military role, trade or branch term, e.g. 'REME vehicle "
            "mechanic', 'RLC logistics', 'Royal Signals'."
        ),
        min_length=1,
        max_length=120,
    )


@mcp.tool(
    name="cpn_translate_military_role",
    annotations={
        "title": "Translate a military role to civilian occupations (curated seed)",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False,  # local curated lookup, no external calls
    },
)
async def cpn_translate_military_role(params: MilitaryRoleQuery) -> TranslationResult:
    """Map a UK military role to candidate civilian SOC2020 occupations.

    Matches the role against a curated v0 seed and returns candidate occupations
    with a rationale and a curator confidence (high/medium/low). This is an
    editorial starting point to validate with a careers adviser, NOT a
    determination. Roles outside the seed return no candidates with a note: in
    that case translate the role yourself, then ground and rank the occupations
    with the other tools.

    Args:
        params (MilitaryRoleQuery): contains:
            - role (str): free-text military role/trade/branch.

    Returns:
        TranslationResult: query, matched_trades (list[str]), candidates
        (list of {soc_code, title, rationale, confidence, trade_key}), note.

    Examples:
        - "REME vehicle mechanic" -> vehicle technician, maintenance fitter
        - "RLC logistics" -> logistics/storage management roles
        - Feed the returned soc_codes into cpn_rank_occupations to get a shortlist.
    """
    try:
        return translate_military_role(params.role, _STORE)
    except Exception as e:
        return TranslationResult(
            query=params.role,
            note=f"Translation failed unexpectedly ({type(e).__name__}). Please try again.",
        )


class RankOccupationsQuery(BaseModel):
    """Input for ranking candidate occupations."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    soc_codes: list[str] = Field(
        ...,
        description="SOC2020 codes to rank, e.g. ['5231', '5223', '1241'].",
        min_length=1,
        max_length=12,
    )
    weights: dict[str, float] | None = Field(
        default=None,
        description=(
            "Optional weights for the signals 'pay', 'demand', 'growth' "
            "(default 0.4/0.2/0.4). Need not sum to 1."
        ),
    )


@mcp.tool(
    name="cpn_rank_occupations",
    annotations={
        "title": "Rank occupations by cited pay, demand and 2035 projection",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True,  # fetches live employment per candidate
    },
)
async def cpn_rank_occupations(params: RankOccupationsQuery) -> RankResult:
    """Rank candidate SOC2020 occupations on cited labour-market signals.

    Scores each occupation on median annual pay, current employment level and
    projected 2035 growth, each min-max normalised across the shortlist and
    combined by transparent weights. Scores are a relative ranking aid within
    the shortlist, not absolute ratings. Skills fit and personal circumstances
    are deliberately left for the user's Claude and a careers adviser. Missing
    figures are dropped from a candidate's score, never fabricated.

    Args:
        params (RankOccupationsQuery): contains:
            - soc_codes (list[str]): 1-12 SOC2020 codes to rank.
            - weights (dict|null): optional pay/demand/growth weights.

    Returns:
        RankResult: weights (dict), ranked (list of {rank, soc_code, title,
        score, components, inputs, citations, note}), note. Each ranked
        occupation carries the citations for the figures behind its score.

    Examples:
        - Rank a translated shortlist: soc_codes=["5231","5223","1241"]
        - Prioritise growth: weights={"pay":0.2,"demand":0.2,"growth":0.6}
    """
    try:
        return await rank_occupations(params.soc_codes, _STORE, weights=params.weights)
    except Exception as e:
        return RankResult(
            weights=params.weights or {},
            note=f"Ranking failed unexpectedly ({type(e).__name__}). Please try again.",
        )


@mcp.tool(
    name="cpn_render_plan",
    annotations={
        "title": "Render a transition plan into a self-contained HTML artifact",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False,  # pure render, no external calls
    },
)
async def cpn_render_plan(plan: TransitionPlan) -> str:
    """Bake an assembled transition plan into one self-contained HTML document.

    This is the publish-from-server step. Assemble the plan yourself from the
    other tools' cited figures plus your own prose (profile summary, skills gap,
    route signposts), then call this to get inert HTML to present as an artifact.
    The HTML has inline styles only, no scripts, no external resources and no
    callbacks, so the artifact never calls MCP from inside the iframe (that path
    is broken). All text is HTML-escaped, and the guidance-not-determination
    banner, per-figure citations, caveats and support signposting are always
    rendered.

    Args:
        plan (TransitionPlan): the assembled plan, with fields:
            - subject (str), from_role (str), profile_summary (str)
            - assumptions (list[str])
            - shortlist (list of {soc_code, title, fit, rationale, pay,
              employment, outlook}); pay/employment/outlook are
              {value, source, as_of} or null
            - recommended ({soc_code, title, summary, pay, employment, outlook,
              skills_gap{have,partial,build}, routes})
            - caveats (list[str]), support (list[str]), generated_on (str)

    Returns:
        str: a complete, self-contained HTML document to display as an artifact.

    Examples:
        - After ranking and profiling, assemble the plan and call this to publish.
    """
    try:
        return render_plan(plan)
    except Exception as e:
        return (
            "<!doctype html><html lang='en'><body>"
            f"<p>Could not render the plan ({escape(type(e).__name__)}). Please try again.</p>"
            "</body></html>"
        )
