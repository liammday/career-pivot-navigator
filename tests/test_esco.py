"""Parsing an ESCO occupation resource into skills (pure; fetch is a live test)."""

from cpn.lmi.esco import parse_skills
from cpn.lmi.models import SkillsResult

OCCUPATION_JSON = {
    "title": "software developer",
    "_links": {
        "hasEssentialSkill": [
            {
                "title": "analyse software specifications",
                "skillType": "http://data.europa.eu/esco/skill-type/skill",
            },
            {
                "title": "programming",
                "skillType": "http://data.europa.eu/esco/skill-type/knowledge",
            },
        ],
        "hasOptionalSkill": [
            {
                "title": "use version control systems",
                "skillType": "http://data.europa.eu/esco/skill-type/skill",
            },
        ],
    },
}


def test_parse_skills_counts_and_titles():
    result = parse_skills(OCCUPATION_JSON)
    assert isinstance(result, SkillsResult)
    assert result.occupation_title == "software developer"
    assert [s.name for s in result.essential] == ["analyse software specifications", "programming"]
    assert [s.name for s in result.optional] == ["use version control systems"]
    assert all(s.essential for s in result.essential)
    assert all(not s.essential for s in result.optional)


def test_parse_skills_derives_type_from_skill_type_uri():
    result = parse_skills(OCCUPATION_JSON)
    assert result.essential[0].type == "skill"
    assert result.essential[1].type == "knowledge"


def test_parse_skills_handles_missing_optional():
    result = parse_skills({"title": "x", "_links": {"hasEssentialSkill": []}})
    assert result.essential == []
    assert result.optional == []


def test_parse_skills_carries_citation():
    result = parse_skills(OCCUPATION_JSON)
    assert result.citation.licence == "CC BY 4.0"
