"""Deterministic reconciliation checks against the synthetic DWR fixtures."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "demo"
sys.path.insert(0, str(DEMO))

from generate_mock_dwr import (  # noqa: E402
    generate_test_pair_co21,
    generate_test_pair_co56,
    generate_test_pair_with_discrepancy,
)
from reconcile import parse_dwr_markdown, reconcile_dwrs  # noqa: E402


def _reconcile(pair_factory):
    ca_md, con_md = pair_factory()
    ca = parse_dwr_markdown(ca_md, "pair__CA__.md")
    con = parse_dwr_markdown(con_md, "pair__Contractor__.md")
    return reconcile_dwrs(ca, con)


def test_co21_all_match():
    result = _reconcile(generate_test_pair_co21)
    assert result.change_order == "CO-21"
    assert len(result.items) == 7
    assert result.matches_count == 7
    assert result.flags_count == 0
    assert result.new_count == 0
    assert result.missing_count == 0


def test_co56_all_match():
    result = _reconcile(generate_test_pair_co56)
    assert result.change_order == "CO-56"
    assert len(result.items) == 7
    assert result.matches_count == 7
    assert result.flags_count == 0


def test_co99_flags_and_new_items():
    result = _reconcile(generate_test_pair_with_discrepancy)
    by_desc = {item.description: item for item in result.items}

    foreman = by_desc["Foreman"]
    assert foreman.ca_value == 8.0
    assert foreman.contractor_value == 10.0
    assert foreman.variance_pct == 25.0
    assert foreman.status == "FLAG"

    flagperson = by_desc["Flagperson"]
    assert flagperson.ca_value is None
    assert flagperson.contractor_value == 8.0
    assert flagperson.status == "NEW"

    dump = by_desc["INTL TANDEM DUMP"]
    assert round(dump.variance_pct, 1) == 33.3
    assert dump.status == "FLAG"

    granular = next(item for item in result.items if "Granular B Type II" in item.description)
    assert granular.ca_value == 45.0
    assert granular.contractor_value == 52.0
    assert round(granular.variance_pct, 1) == 15.6
    assert granular.status == "FLAG"

    assert result.matches_count == 3
    assert result.flags_count == 3
    assert result.new_count == 2
    assert result.missing_count == 0
    assert len(result.items) == 8
