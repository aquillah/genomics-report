"""Tests for src/metadata.py — load, validate, filter, and count functions."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from src.metadata import (
    filter_by_period,
    get_cumulative_count,
    get_current_month_count,
    get_delta_vs_previous_month,
    load_metadata,
    validate_metadata,
)

FIXTURE = Path(__file__).parent / "fixtures" / "sample_metadata.tsv"


# ── load_metadata ─────────────────────────────────────────────────────────────

def test_load_metadata_returns_dataframe():
    df = load_metadata(FIXTURE)
    assert isinstance(df, pd.DataFrame)


def test_load_metadata_has_required_columns():
    df = load_metadata(FIXTURE)
    for col in ["sample_id", "collection_date", "lineage", "location", "virus_type", "submitter"]:
        assert col in df.columns, f"Missing column: {col}"


def test_load_metadata_collection_date_is_datetime():
    df = load_metadata(FIXTURE)
    assert pd.api.types.is_datetime64_any_dtype(df["collection_date"])


def test_load_metadata_raises_on_missing_file():
    with pytest.raises(FileNotFoundError):
        load_metadata(Path("does_not_exist.tsv"))


# ── validate_metadata ─────────────────────────────────────────────────────────

def test_validate_metadata_passes_fixture():
    df = load_metadata(FIXTURE)
    is_valid, errors = validate_metadata(df)
    assert is_valid, f"Unexpected validation errors: {errors}"


def test_validate_metadata_fails_missing_column():
    df = load_metadata(FIXTURE).drop(columns=["sample_id"])
    is_valid, errors = validate_metadata(df)
    assert not is_valid
    assert any("sample_id" in e for e in errors)


def test_validate_metadata_fails_invalid_virus_type():
    df = load_metadata(FIXTURE).copy()
    df.loc[0, "virus_type"] = "UnknownVirus"
    is_valid, errors = validate_metadata(df)
    assert not is_valid
    assert any("virus_type" in e for e in errors)


def test_validate_metadata_fails_duplicate_sample_ids():
    df = load_metadata(FIXTURE).copy()
    df = pd.concat([df, df.iloc[[0]]], ignore_index=True)
    is_valid, errors = validate_metadata(df)
    assert not is_valid
    assert any("duplicate" in e.lower() for e in errors)


# ── filter_by_period ──────────────────────────────────────────────────────────

def test_filter_by_period_year():
    df = load_metadata(FIXTURE)
    filtered = filter_by_period(df, years=[2023], months=list(range(1, 13)))
    assert filtered["collection_date"].dt.year.eq(2023).all()
    assert len(filtered) > 0


def test_filter_by_period_month():
    df = load_metadata(FIXTURE)
    filtered = filter_by_period(df, years=[2023, 2024], months=[1, 2])
    assert filtered["collection_date"].dt.month.isin([1, 2]).all()


def test_filter_by_period_does_not_mutate():
    df = load_metadata(FIXTURE)
    original_len = len(df)
    filter_by_period(df, years=[2023], months=[1])
    assert len(df) == original_len


def test_filter_by_period_raises_without_collection_date():
    df = load_metadata(FIXTURE).drop(columns=["collection_date"])
    with pytest.raises(ValueError, match="collection_date"):
        filter_by_period(df, years=[2023], months=[1])


# ── count helpers ─────────────────────────────────────────────────────────────

def test_get_cumulative_count():
    df = load_metadata(FIXTURE)
    assert get_cumulative_count(df) == len(df)


def test_get_current_month_count_known_date():
    df = load_metadata(FIXTURE)
    # Fixture has SYNTH_001 and SYNTH_002 in January 2023
    count = get_current_month_count(df, reference_date=date(2023, 1, 31))
    assert count == 2


def test_get_delta_vs_previous_month_positive():
    df = load_metadata(FIXTURE)
    # Feb 2023 has 3 rows; Jan 2023 has 2 rows → delta > 0
    delta = get_delta_vs_previous_month(df, reference_date=date(2023, 2, 28))
    assert delta > 0


def test_get_delta_no_previous_data():
    df = load_metadata(FIXTURE)
    # No data before Jan 2023 → previous month (Dec 2022) = 0 → returns 0.0
    delta = get_delta_vs_previous_month(df, reference_date=date(2023, 1, 31))
    assert delta == 0.0
