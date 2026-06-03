"""Matching a free-text military role to curated civilian SOC candidates (pure)."""

from cpn.lmi.models import TranslationResult
from cpn.lmi.taxonomy import translate

SEED = [
    {
        "trade_key": "vehicle_mechanic",
        "aliases": "REME;vehicle mechanic;mechanic",
        "candidate_soc": "5231",
        "rationale": "Direct equivalent",
        "confidence": "high",
    },
    {
        "trade_key": "vehicle_mechanic",
        "aliases": "REME;vehicle mechanic;mechanic",
        "candidate_soc": "5223",
        "rationale": "Transferable fitting",
        "confidence": "medium",
    },
    {
        "trade_key": "logistics_supply",
        "aliases": "RLC;logistics;stores",
        "candidate_soc": "1243",
        "rationale": "Logistics management",
        "confidence": "high",
    },
]
SOC = {
    "5231": {
        "soc_code": "5231",
        "title": "Vehicle technicians, mechanics and electricians",
        "level": "4",
    },
    "5223": {
        "soc_code": "5223",
        "title": "Metal working production and maintenance fitters",
        "level": "4",
    },
    "1243": {"soc_code": "1243", "title": "Managers in logistics", "level": "4"},
}


def test_matches_trade_and_returns_candidates_high_first():
    r = translate(SEED, SOC, "REME vehicle mechanic")
    assert isinstance(r, TranslationResult)
    assert "vehicle_mechanic" in r.matched_trades
    assert [c.soc_code for c in r.candidates] == ["5231", "5223"]
    assert r.candidates[0].title == "Vehicle technicians, mechanics and electricians"
    assert r.candidates[0].confidence == "high"
    assert r.candidates[0].rationale


def test_note_flags_curated_seed_and_not_a_determination():
    r = translate(SEED, SOC, "logistics")
    assert "determination" in r.note.lower()
    assert "validate" in r.note.lower()


def test_matches_multiple_trades_unions_candidates():
    r = translate(SEED, SOC, "vehicle mechanic and logistics")
    assert set(r.matched_trades) == {"vehicle_mechanic", "logistics_supply"}
    assert {"5231", "5223", "1243"} == {c.soc_code for c in r.candidates}


def test_no_match_returns_empty_and_tells_claude_to_translate():
    r = translate(SEED, SOC, "underwater basket weaver")
    assert r.candidates == []
    assert r.matched_trades == []
    assert "translate" in r.note.lower()


def test_short_alias_does_not_match_inside_other_words():
    # 'mechanic' must not be matched by a bare two-letter token; word boundaries.
    seed = [
        {
            "trade_key": "marine",
            "aliases": "ME;marine engineer",
            "candidate_soc": "5223",
            "rationale": "x",
            "confidence": "low",
        }
    ]
    r = translate(seed, SOC, "vehicle mechanic")  # contains 'me' inside 'mechanic'
    assert r.matched_trades == []
