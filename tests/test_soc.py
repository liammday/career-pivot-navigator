"""Resolving a SOC code or a free-text occupation title to a SOC unit group."""

from cpn.lmi.soc import resolve

RECORDS = [
    {"soc_code": "223", "title": "Nursing Professionals", "level": "3"},
    {"soc_code": "2231", "title": "Midwifery nurses", "level": "4"},
    {"soc_code": "2232", "title": "Community nurses", "level": "4"},
    {"soc_code": "2233", "title": "Specialist nurses", "level": "4"},
    {"soc_code": "5241", "title": "Electricians and electrical fitters", "level": "4"},
    {
        "soc_code": "2134",
        "title": "Programmers and software development professionals",
        "level": "4",
    },
]


def test_resolve_by_exact_soc_code():
    r = resolve(RECORDS, "2231")
    assert r.matched is not None
    assert r.matched.soc_code == "2231"
    assert r.matched.title == "Midwifery nurses"
    assert r.matched_from == "soc_code"
    assert r.alternatives == []


def test_resolve_unknown_soc_code_returns_no_match():
    r = resolve(RECORDS, "0000")
    assert r.matched is None
    assert r.matched_from is None


def test_resolve_by_title_substring():
    r = resolve(RECORDS, "electrician")
    assert r.matched is not None
    assert r.matched.soc_code == "5241"
    assert r.matched_from == "title"


def test_resolve_exact_title_match_wins():
    r = resolve(RECORDS, "midwifery nurses")
    assert r.matched.soc_code == "2231"
    assert r.matched_from == "title"


def test_resolve_ambiguous_title_returns_alternatives():
    r = resolve(RECORDS, "nurses")
    assert r.matched is not None
    assert r.matched.level == 4
    codes = {r.matched.soc_code} | {a.soc_code for a in r.alternatives}
    assert codes == {"2231", "2232", "2233"}


def test_resolve_no_title_match():
    r = resolve(RECORDS, "xyzzy")
    assert r.matched is None
    assert r.alternatives == []
