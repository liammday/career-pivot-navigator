"""Parsing Nomis APS employment CSV (pure; the network fetch is a live test)."""

from cpn.lmi.models import DemandFigure
from cpn.lmi.nomis import parse_employment

NORMAL = (
    "GEOGRAPHY_NAME,DATE_NAME,SOC2020_FULL_NAME,OBS_VALUE,OBS_STATUS_NAME\r\n"
    '"United Kingdom","Jan 2025-Dec 2025","2231 : Midwifery nurses","37600","Normal Value"\r\n'
)
SUPPRESSED = (
    "GEOGRAPHY_NAME,DATE_NAME,SOC2020_FULL_NAME,OBS_VALUE,OBS_STATUS_NAME\r\n"
    '"United Kingdom","Jan 2025-Dec 2025","9999 : Tiny occupation","","Not available"\r\n'
)


def test_parse_employment_normal_value():
    fig = parse_employment(NORMAL)
    assert isinstance(fig, DemandFigure)
    assert fig.employment == 37600
    assert fig.period == "Jan 2025-Dec 2025"
    assert fig.status == "Normal Value"
    assert fig.citation.attribution == "Source: Office for National Statistics"
    assert fig.citation.as_of == "Jan 2025-Dec 2025"


def test_parse_employment_suppressed_returns_none():
    assert parse_employment(SUPPRESSED) is None


def test_parse_employment_empty_body_returns_none():
    header = "GEOGRAPHY_NAME,DATE_NAME,SOC2020_FULL_NAME,OBS_VALUE,OBS_STATUS_NAME\r\n"
    assert parse_employment(header) is None
