"""Deterministic ranking of candidate occupations (pure, transparent components)."""

import pytest

from cpn.lmi.models import RankResult
from cpn.lmi.rank import DEFAULT_WEIGHTS, rank


def items_abc():
    return [
        {"soc_code": "A", "title": "A", "pay": 40000, "employment": 200000, "growth": 15.0},
        {"soc_code": "B", "title": "B", "pay": 30000, "employment": 50000, "growth": -5.0},
        {"soc_code": "C", "title": "C", "pay": 35000, "employment": 100000, "growth": 5.0},
    ]


def test_rank_orders_by_weighted_score():
    res = rank(items_abc())
    assert isinstance(res, RankResult)
    assert [r.soc_code for r in res.ranked] == ["A", "C", "B"]
    assert [r.rank for r in res.ranked] == [1, 2, 3]
    assert res.ranked[0].score == pytest.approx(1.0)
    assert res.ranked[-1].score == pytest.approx(0.0)
    assert res.weights == DEFAULT_WEIGHTS


def test_missing_all_components_is_flagged_and_ranked_last():
    items = items_abc() + [
        {"soc_code": "D", "title": "D", "pay": None, "employment": None, "growth": None}
    ]
    res = rank(items)
    d = next(r for r in res.ranked if r.soc_code == "D")
    assert d.score == 0.0
    assert d.note and "data" in d.note.lower()
    assert res.ranked[-1].soc_code == "D"


def test_partial_components_still_scored():
    items = [
        {"soc_code": "X", "title": "X", "pay": 40000, "employment": None, "growth": None},
        {"soc_code": "Y", "title": "Y", "pay": 20000, "employment": None, "growth": None},
    ]
    res = rank(items)
    assert [r.soc_code for r in res.ranked] == ["X", "Y"]
    assert res.ranked[0].components["pay"] == pytest.approx(1.0)
    assert res.ranked[0].components["demand"] is None


def test_caller_weights_change_order():
    items = [
        {"soc_code": "P", "title": "P", "pay": 50000, "employment": 100, "growth": -10.0},
        {"soc_code": "Q", "title": "Q", "pay": 20000, "employment": 100, "growth": 20.0},
    ]
    assert rank(items, {"pay": 1, "demand": 0, "growth": 0}).ranked[0].soc_code == "P"
    assert rank(items, {"pay": 0, "demand": 0, "growth": 1}).ranked[0].soc_code == "Q"


def test_single_item_scores_one():
    res = rank([{"soc_code": "Z", "title": "Z", "pay": 30000, "employment": 100, "growth": 1.0}])
    assert res.ranked[0].score == pytest.approx(1.0)
