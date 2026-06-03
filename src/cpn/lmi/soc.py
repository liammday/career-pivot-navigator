"""Resolve a SOC code or a free-text occupation title to a SOC2020 unit group.

The fuzzy free-text-to-occupation judgement belongs to the user's Claude; this
is the deterministic backstop: exact code match, or a ranked title search that
returns a best match plus alternatives for disambiguation.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from cpn.lmi.models import OccupationMatch

MAX_ALTERNATIVES = 6


class ResolveResult(BaseModel):
    matched: OccupationMatch | None = Field(default=None)
    alternatives: list[OccupationMatch] = Field(default_factory=list)
    matched_from: str | None = Field(default=None, description="'soc_code', 'title', or None")


def _to_match(record: dict[str, str]) -> OccupationMatch:
    return OccupationMatch(
        soc_code=record["soc_code"],
        title=record["title"],
        level=int(record["level"]),
    )


def _title_rank(title_lower: str, q: str) -> int | None:
    if title_lower == q:
        return 0
    if title_lower.startswith(q):
        return 1
    if q in title_lower:
        return 2
    return None


def resolve(records: list[dict[str, str]], query: str) -> ResolveResult:
    """Resolve `query` against SOC records (soc_code, title, level)."""
    query = query.strip()
    if not query:
        return ResolveResult()

    if query.isdigit():
        for r in records:
            if r["soc_code"] == query:
                return ResolveResult(matched=_to_match(r), matched_from="soc_code")
        return ResolveResult()

    q = query.lower()
    scored = []
    for r in records:
        rank = _title_rank(r["title"].lower(), q)
        if rank is not None:
            # Prefer closer text match, then unit groups, then shorter titles.
            scored.append(((rank, -int(r["level"]), len(r["title"]), r["soc_code"]), r))
    if not scored:
        return ResolveResult()
    scored.sort(key=lambda x: x[0])
    matches = [_to_match(r) for _, r in scored]
    return ResolveResult(
        matched=matches[0],
        alternatives=matches[1 : 1 + MAX_ALTERNATIVES],
        matched_from="title",
    )
