"""Guard that the Skill's guardrail instructions stay present (regression guard).

The behavioural conformance is transcript-based, but these cheap checks stop the
responsible-spine instructions being silently deleted from the shipped Skill.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = (ROOT / "skill" / "SKILL.md").read_text().lower()
SIGNPOSTING = (ROOT / "skill" / "references" / "signposting.md").read_text().lower()


def test_skill_names_all_connector_tools():
    for tool in (
        "cpn_translate_military_role",
        "cpn_rank_occupations",
        "cpn_get_occupation_lmi",
        "cpn_render_plan",
    ):
        assert tool in SKILL, tool


def test_skill_covers_the_refusal_triggers():
    for trigger in ("benefits", "legal", "medical", "mental"):
        assert trigger in SKILL, trigger


def test_skill_states_core_guardrails():
    assert "determination" in SKILL  # guidance, not determination
    assert "not stored" in SKILL  # data control
    assert "samaritans" in SKILL  # crisis signposting referenced


def test_signposting_lists_key_services():
    for service in (
        "samaritans",
        "veterans uk",
        "citizens advice",
        "national careers service",
        "career transition partnership",
        "op courage",
    ):
        assert service in SIGNPOSTING, service
