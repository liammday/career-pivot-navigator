"""Pay lookups from the shipped ASHE table (pure, no I/O)."""

from cpn.lmi.ashe import build_pay, lookup_pay
from cpn.lmi.models import PayFigure

ROW_2231 = {
    "soc_code": "2231",
    "gross_weekly_median": "577",
    "gross_weekly_mean": "571",
    "gross_annual_median": "29638",
    "gross_annual_mean": "29128",
    "annual_median_cv": "4.0",
    "reliability": "precise",
}
ROW_ANNUAL_SUPPRESSED = {
    "soc_code": "9999",
    "gross_weekly_median": "400",
    "gross_weekly_mean": "410",
    "gross_annual_median": "",
    "gross_annual_mean": "",
    "annual_median_cv": "",
    "reliability": "suppressed",
}


def test_build_pay_maps_full_row():
    pay = build_pay(ROW_2231)
    assert isinstance(pay, PayFigure)
    assert pay.gross_annual_median == 29638
    assert pay.gross_annual_mean == 29128
    assert pay.gross_weekly_median == 577
    assert pay.reliability == "precise"
    assert pay.citation.source.startswith("Office for National Statistics")
    assert pay.citation.licence == "Open Government Licence v3.0"


def test_build_pay_leaves_suppressed_values_none():
    pay = build_pay(ROW_ANNUAL_SUPPRESSED)
    assert pay.gross_annual_median is None
    assert pay.gross_weekly_median == 400


def test_lookup_pay_direct_hit_does_not_fall_back():
    table = {"2231": ROW_2231}
    pay, used_soc, fell_back = lookup_pay(table, "2231")
    assert pay.gross_annual_median == 29638
    assert used_soc == "2231"
    assert fell_back is False


def test_lookup_pay_falls_back_to_three_digit_parent():
    parent = dict(ROW_2231, soc_code="223")
    table = {"223": parent}  # 4-digit 2231 absent
    pay, used_soc, fell_back = lookup_pay(table, "2231")
    assert pay is not None
    assert used_soc == "223"
    assert fell_back is True


def test_lookup_pay_returns_none_when_absent():
    pay, used_soc, fell_back = lookup_pay({}, "2231")
    assert pay is None
    assert fell_back is False
