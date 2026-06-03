"""Career Pivot Navigator MCP server.

Exposes the deterministic labour-market data layer as MCP tools. No language
model lives here: every figure is looked up or fetched from an open, cited
source, never generated. Reasoning (profile parsing, role translation, plan
prose) happens in the user's own Claude, guided by the Skill.
"""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, ConfigDict, Field

from cpn.lmi.models import OccupationProfile
from cpn.lmi.service import GUIDANCE, build_occupation_lmi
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
