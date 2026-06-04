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


class RoleCandidate(BaseModel):
    """A curated civilian occupation suggested for a military role."""

    soc_code: str = Field(description="Candidate SOC2020 code")
    title: str = Field(description="SOC2020 occupation title")
    rationale: str = Field(description="Why this is a plausible civilian destination")
    confidence: str = Field(description="Curator confidence: high / medium / low")
    trade_key: str = Field(description="Seed trade the candidate came from")


class TranslationResult(BaseModel):
    """Curated civilian candidates for a free-text military role."""

    query: str = Field(description="The military role queried")
    matched_trades: list[str] = Field(default_factory=list, description="Seed trades matched")
    candidates: list[RoleCandidate] = Field(default_factory=list)
    note: str = Field(description="Curated-seed disclaimer or guidance when unmatched")


class RankedOccupation(BaseModel):
    """One occupation in a ranked shortlist, with transparent score components."""

    rank: int = Field(description="1-based position in the shortlist")
    soc_code: str
    title: str
    score: float = Field(description="Overall score, 0-1, relative within this shortlist")
    components: dict[str, float | None] = Field(
        description="Normalised 0-1 components: pay, demand, growth (null if unavailable)"
    )
    inputs: dict[str, float | None] = Field(
        description="Raw figures behind the score: pay, employment, growth"
    )
    citations: list[Citation] = Field(default_factory=list)
    note: str | None = None


class RankResult(BaseModel):
    """A ranked shortlist plus the weights and method used."""

    weights: dict[str, float] = Field(description="Weights applied to pay/demand/growth")
    ranked: list[RankedOccupation] = Field(default_factory=list)
    note: str = Field(description="How to read the scores")


class CitedValue(BaseModel):
    """A single figure with its source and as-of date, ready to display."""

    value: str = Field(description="Display value, e.g. '£37,342/yr median'")
    source: str = Field(description="Source name, e.g. 'ONS ASHE'")
    as_of: str = Field(description="Vintage or period, e.g. '2021 provisional'")


class ShortlistItem(BaseModel):
    """One occupation in the rendered shortlist."""

    soc_code: str
    title: str
    fit: str = Field(description="Fit label, e.g. 'direct', 'close', 'stretch'")
    rationale: str
    pay: CitedValue | None = None
    employment: CitedValue | None = None
    outlook: CitedValue | None = None


class SkillsGap(BaseModel):
    """The skills gap for the recommended occupation."""

    have: list[str] = Field(default_factory=list)
    partial: list[str] = Field(default_factory=list)
    build: list[str] = Field(default_factory=list)


class RecommendedOccupation(BaseModel):
    """The recommended focus occupation, with its cited figures and plan."""

    soc_code: str
    title: str
    summary: str
    pay: CitedValue | None = None
    employment: CitedValue | None = None
    outlook: CitedValue | None = None
    skills_gap: SkillsGap
    routes: list[str] = Field(default_factory=list, description="Official route signposts")


class TransitionPlan(BaseModel):
    """The full plan to bake into the artifact. Assembled by the user's Claude."""

    subject: str = Field(default="your", description="Whose plan, e.g. a name or 'your'")
    from_role: str = Field(description="The military role being transitioned from")
    profile_summary: str = Field(description="Short structured summary of the person")
    assumptions: list[str] = Field(default_factory=list)
    shortlist: list[ShortlistItem] = Field(default_factory=list)
    recommended: RecommendedOccupation
    caveats: list[str] = Field(default_factory=list)
    support: list[str] = Field(default_factory=list, description="Support signposting lines")
    generated_on: str = Field(description="Date the plan was generated, e.g. '2026-06-03'")
