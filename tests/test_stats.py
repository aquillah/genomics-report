"""Tests for src/stats.py — yearly counts, monthly counts, lineage proportions."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from src.metadata import load_metadata
from src.stats import lineage_proportions, monthly_counts, yearly_counts

FIXTURE = Path(__file__).parent / "fixtures" / "sample_metadata.tsv"


@pytest.fixture
def df():
    return load_metadata(FIXTURE)


# ── yearly_counts ─────────────────────────────────────────────────────────────

def test_yearly_counts_columns(df):
    result = yearly_counts(df)
    assert list(result.columns) == ["year", "count"]


def test_yearly_counts_sorted(df):
    result = yearly_counts(df)
    assert result["year"].is_monotonic_increasing


def test_yearly_counts_includes_2023_and_2024(df):
    result = yearly_counts(df)
    years = result["year"].tolist()
    assert 2023 in years
    assert 2024 in years


def test_yearly_counts_total_matches_fixture(df):
    result = yearly_counts(df)
    assert result["count"].sum() == len(df)


# ── monthly_counts ────────────────────────────────────────────────────────────

def test_monthly_counts_has_12_rows(df):
    result = monthly_counts(df, year=2023)
    assert len(result) == 12


def test_monthly_counts_columns(df):
    result = monthly_counts(df, year=2023)
    assert list(result.columns) == ["month", "count"]


def test_monthly_counts_zero_fill(df):
    # All 12 months present even if some have zero sequences
    result = monthly_counts(df, year=2023)
    assert (result["month"] == list(range(1, 13))).all()


def test_monthly_counts_january_2023(df):
    result = monthly_counts(df, year=2023)
    jan_count = result.loc[result["month"] == 1, "count"].iloc[0]
    assert jan_count == 2    # SYNTH_001 and SYNTH_002


def test_monthly_counts_empty_year(df):
    result = monthly_counts(df, year=2000)
    assert result["count"].sum() == 0


# ── lineage_proportions ───────────────────────────────────────────────────────

def test_lineage_proportions_columns(df):
    result = lineage_proportions(df, min_freq=0.01)
    assert {"year_month", "lineage", "count", "proportion"}.issubset(result.columns)


def test_lineage_proportions_monthly_sum_close_to_1(df):
    result = lineage_proportions(df, min_freq=0.0)
    month_sums = result.groupby("year_month")["proportion"].sum()
    assert (month_sums.round(6) == 1.0).all(), f"Monthly proportions don't sum to 1: {month_sums}"


def test_lineage_proportions_min_freq_collapses_rare(df):
    # With min_freq=0.5, many lineages should be collapsed into 'Other'
    result = lineage_proportions(df, min_freq=0.5)
    assert "Other" in result["lineage"].values


def test_lineage_proportions_sorted(df):
    result = lineage_proportions(df, min_freq=0.01)
    periods = result["year_month"].tolist()
    assert periods == sorted(periods)
