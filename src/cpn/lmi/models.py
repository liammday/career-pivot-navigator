"""Output models for the labour-market profile.

Each figure embeds the `Citation` that grounds it. Optional fields are None when
a figure is unavailable; the accompanying note (on the figure or the profile)
explains why. Nothing here is ever fabricated to fill a gap.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from cpn.lmi.provenance import Citation


class OccupationMatch(BaseModel):
    """A SOC2020 occupation the query resolved to."""

    soc_code: str = Field(description="SOC2020 code, e.g. '2231'")
    title: str = Field(description="SOC2020 occupation title")
    level: int = Field(description="SOC level: 1 (major) to 4 (unit group)")


class PayFigure(BaseModel):
    """Gross pay for an occupation, from ONS ASHE."""

    gross_weekly_median: int | None = Field(
        default=None, description="Median gross weekly pay, GBP"
    )
    gross_weekly_mean: int | None = Field(default=None, description="Mean gross weekly pay, GBP")
    gross_annual_median: int | None = Field(
        default=None, description="Median gross annual pay, GBP"
    )
    gross_annual_mean: int | None = Field(default=None, description="Mean gross annual pay, GBP")
    reliability: str = Field(description="ONS reliability band for the median estimate")
    basis: str = Field(default="all employees", description="Population the estimate covers")
    citation: Citation


class Skill(BaseModel):
    """A single occupation skill from ESCO."""

    name: str = Field(description="Skill or knowledge label")
    type: str = Field(description="ESCO skill type, e.g. 'skill' or 'knowledge'")
    essential: bool = Field(description="True if essential, False if optional for the occupation")


class SkillsResult(BaseModel):
    """Skills for an occupation, from ESCO."""

    occupation_title: str = Field(description="ESCO occupation title the skills belong to")
    essential: list[Skill] = Field(default_factory=list)
    optional: list[Skill] = Field(default_factory=list)
    citation: Citation


class DemandFigure(BaseModel):
    """Current employment level for an occupation, from ONS APS via Nomis."""

    employment: int = Field(description="People employed in this occupation (UK)")
    period: str = Field(description="Reference period, e.g. 'Jan 2025-Dec 2025'")
    status: str = Field(description="ONS observation status, e.g. 'Normal Value'")
    citation: Citation


class ProjectionFigure(BaseModel):
    """Projected employment for an occupation, from the DfE Skills Imperative 2035."""

    base_year: int = Field(description="Base year of the projection")
    base_employment: int = Field(description="Employment in the base year")
    end_year: int = Field(description="Horizon year of the projection")
    end_employment: int = Field(description="Projected employment in the horizon year")
    net_change: int = Field(description="Projected change in employment, base to horizon")
    pct_change: float = Field(description="Projected percentage change, base to horizon")
    direction: str = Field(description="growing / broadly stable / declining")
    resolution_note: str = Field(description="Caveat about the projection's granularity")
    citation: Citation


class OccupationProfile(BaseModel):
    """The full cited labour-market profile for one occupation.

    Any data point that could not be grounded is None with an accompanying note;
    nothing is ever filled in by guessing.
    """

    query: str = Field(description="The original query (SOC code or title)")
    occupation: OccupationMatch | None = Field(default=None, description="Resolved occupation")
    matched_from: str | None = Field(default=None, description="'soc_code', 'title', or None")
    alternatives: list[OccupationMatch] = Field(
        default_factory=list, description="Other plausible occupations for disambiguation"
    )
    pay: PayFigure | None = None
    pay_note: str | None = None
    demand: DemandFigure | None = None
    demand_note: str | None = None
    projection: ProjectionFigure | None = None
    projection_note: str | None = None
    skills: SkillsResult | None = None
    skills_note: str | None = None
    notes: list[str] = Field(default_factory=list, description="General caveats about the profile")
    guidance: str = Field(description="Guidance-not-determination disclaimer")
