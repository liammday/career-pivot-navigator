"""The shipped data files load and key lookups resolve (local files, no network)."""

from cpn.lmi.soc import resolve
from cpn.lmi.store import load_store


def test_store_loads_expected_tables():
    store = load_store()
    assert len(store.soc_records) == 552  # 412 unit + 104 minor + 26 sub-major + 9 major + total
    assert len(store.projections) == 412
    assert len(store.ashe) == 551
    assert len(store.esco) == 41
    assert len(store.military_seed) == 41


def test_known_lookups_resolve():
    store = load_store()
    assert store.soc_by_code["2231"]["nomis_value"] == "80"
    assert store.ashe["2231"]["gross_annual_median"] == "29638"
    assert store.projections["2231"]["end_employment"] == "48823"
    assert store.esco["2231"]["esco_uri"].startswith("http")


def test_resolve_against_real_soc_table():
    store = load_store()
    r = resolve(store.soc_records, "2231")
    assert r.matched.title == "Midwifery nurses"
