"""Skills per occupation from the ESCO API.

Live, keyless, CC BY 4.0. `parse_skills` is pure; `fetch_skills` performs the
HTTP request for a given ESCO occupation URI and delegates parsing.
"""

from __future__ import annotations

import httpx

from cpn.lmi.models import Skill, SkillsResult
from cpn.lmi.provenance import citation

ESCO_BASE = "https://ec.europa.eu/esco/api"
ESCO_AS_OF = "ESCO v1.2"
TIMEOUT = 30.0


def _skill_type(skill_type_uri: str | None) -> str:
    """'.../esco/skill-type/knowledge' -> 'knowledge'."""
    if not skill_type_uri:
        return "skill"
    return skill_type_uri.rstrip("/").rsplit("/", 1)[-1]


def _skills(entries: list[dict], essential: bool) -> list[Skill]:
    return [
        Skill(name=e.get("title", ""), type=_skill_type(e.get("skillType")), essential=essential)
        for e in entries
    ]


def parse_skills(occupation_json: dict) -> SkillsResult:
    """Turn an ESCO occupation resource into essential and optional skills."""
    links = occupation_json.get("_links", {})
    return SkillsResult(
        occupation_title=occupation_json.get("title", ""),
        essential=_skills(links.get("hasEssentialSkill", []), essential=True),
        optional=_skills(links.get("hasOptionalSkill", []), essential=False),
        citation=citation("esco", as_of=ESCO_AS_OF, url=ESCO_BASE),
    )


async def fetch_skills(esco_uri: str) -> SkillsResult:
    """Fetch and parse skills for an ESCO occupation URI."""
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        resp = await client.get(
            f"{ESCO_BASE}/resource/occupation",
            params={"uri": esco_uri, "language": "en"},
            headers={"Accept": "application/json"},
        )
        resp.raise_for_status()
        return parse_skills(resp.json())
