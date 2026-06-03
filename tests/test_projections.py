"""Employment-projection lookups from the shipped DfE table (pure, no I/O)."""

from cpn.lmi.models import ProjectionFigure
from cpn.lmi.projections import build_projection, lookup_projection

ROW_2231 = {
    "soc_code": "2231",
    "base_year": "2021",
    "base_employment": "42535",
    "end_year": "2035",
    "end_employment": "48823",
    "net_change": "6288",
    "pct_change": "14.8",
    "direction": "growing",
}


def test_build_projection_maps_row():
    proj = build_projection(ROW_2231)
    assert isinstance(proj, ProjectionFigure)
    assert proj.base_year == 2021
    assert proj.end_year == 2035
    assert proj.base_employment == 42535
    assert proj.end_employment == 48823
    assert proj.net_change == 6288
    assert proj.pct_change == 14.8
    assert proj.direction == "growing"
    assert proj.citation.source.startswith("Department for Education")


def test_build_projection_carries_resolution_caveat():
    proj = build_projection(ROW_2231)
    assert proj.resolution_note
    assert "sub-major" in proj.resolution_note.lower()


def test_lookup_projection_direct_hit():
    proj = lookup_projection({"2231": ROW_2231}, "2231")
    assert proj is not None
    assert proj.end_employment == 48823


def test_lookup_projection_missing_returns_none():
    assert lookup_projection({}, "2231") is None
