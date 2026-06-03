"""End-to-end against the real ONS (Nomis) and ESCO APIs.

Marked `live`: run with `uv run pytest -m live`. Excluded from the default
suite (`-m 'not live'`) so offline runs stay green.
"""

import pytest

from cpn.lmi.service import build_occupation_lmi
from cpn.lmi.store import load_store

pytestmark = [pytest.mark.live, pytest.mark.asyncio]


async def test_full_profile_against_live_apis():
    store = load_store()
    p = await build_occupation_lmi("2231", store)  # Midwifery nurses

    # Shipped-file figures
    assert p.pay.gross_annual_median == 29638
    assert p.projection.end_employment == 48823

    # Live figures
    assert p.demand is not None, p.demand_note
    assert p.demand.employment > 0
    assert p.demand.status == "Normal Value"
    assert p.skills is not None, p.skills_note
    assert len(p.skills.essential) > 0

    # Every present figure is cited
    for figure in (p.pay, p.demand, p.projection, p.skills):
        assert figure.citation.source
        assert figure.citation.licence


async def test_title_query_resolves_live():
    store = load_store()
    p = await build_occupation_lmi("electrician", store)
    assert p.occupation is not None
    assert p.matched_from == "title"
    assert p.demand is not None, p.demand_note
