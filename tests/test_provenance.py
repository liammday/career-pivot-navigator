"""Every figure the server returns must carry a source citation."""

import pytest

from cpn.lmi.provenance import SOURCES, Citation, citation


def test_citation_fills_licence_and_attribution_from_registry():
    c = citation("ons_ashe", as_of="2021")
    assert isinstance(c, Citation)
    assert c.source == "Office for National Statistics (ASHE)"
    assert c.licence == "Open Government Licence v3.0"
    assert c.attribution == "Source: Office for National Statistics"
    assert c.as_of == "2021"


def test_citation_accepts_optional_url():
    c = citation("esco", as_of="ESCO v1.2", url="https://ec.europa.eu/esco/api")
    assert c.url == "https://ec.europa.eu/esco/api"


def test_citation_unknown_source_raises():
    with pytest.raises(KeyError):
        citation("not_a_real_source", as_of="2021")


def test_every_registered_source_has_licence_and_attribution():
    assert SOURCES, "expected a non-empty source registry"
    for key, meta in SOURCES.items():
        assert meta["source"], f"{key} missing source name"
        assert meta["licence"], f"{key} missing licence"
        assert meta["attribution"], f"{key} missing attribution"
