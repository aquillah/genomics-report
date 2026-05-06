"""Metadata loading, validation, and filtering utilities.

Used by both Quarto report chunks and PyShiny dashboard modules.
All functions are stateless and never mutate their inputs.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS: list[str] = [
    "sample_id",
    "collection_date",
    "lineage",
    "location",
    "virus_type",
    "submitter",
]

VALID_VIRUS_TYPES: list[str] = [
    "SARS-CoV-2",
    "Influenza-A",
    "Influenza-B",
    "RSV",
]


def load_metadata(path: Path | str) -> pd.DataFrame:
    """Load a metadata TSV into a DataFrame with collection_date parsed as datetime.

    Args:
        path: Path to the TSV file (raw or cleaned).

    Returns:
        DataFrame with `collection_date` as datetime64 dtype.

    Raises:
        FileNotFoundError: If the path does not exist.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Metadata file not found: {path}")
    return pd.read_csv(path, sep="\t", parse_dates=["collection_date"])


def validate_metadata(df: pd.DataFrame) -> tuple[bool, list[str]]:
    """Validate that a DataFrame satisfies the sequences_metadata data contract.

    Checks for required columns, correct datetime dtype on collection_date,
    null / duplicate sample IDs, and valid virus_type values.

    Args:
        df: DataFrame loaded from sequences_metadata.tsv or metadata_clean.tsv.

    Returns:
        Tuple of (is_valid, error_messages). is_valid is True only when the
        error list is empty.
    """
    errors: list[str] = []

    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        errors.append(f"Missing required columns: {missing}")
        return False, errors    # remaining checks only make sense when all columns are present

    if not pd.api.types.is_datetime64_any_dtype(df["collection_date"]):
        errors.append(
            "'collection_date' must be datetime — ensure parse_dates=['collection_date'] on load"
        )

    null_ids = int(df["sample_id"].isna().sum())
    if null_ids:
        errors.append(f"{null_ids} row(s) have null sample_id")

    dup_ids = int(df["sample_id"].duplicated().sum())
    if dup_ids:
        errors.append(f"{dup_ids} duplicate sample_id value(s)")

    invalid_mask = ~df["virus_type"].isin(VALID_VIRUS_TYPES)
    if invalid_mask.any():
        bad = df.loc[invalid_mask, "virus_type"].unique().tolist()
        errors.append(f"Unexpected virus_type values: {bad}")

    return len(errors) == 0, errors


def filter_by_period(
    df: pd.DataFrame,
    years: list[int],
    months: list[int],
) -> pd.DataFrame:
    """Filter metadata rows to those within the specified years AND months.

    Year and month filters are applied independently (cross-product), so
    years=[2023, 2024], months=[1, 2, 3] returns Jan–Mar from both years.

    Args:
        df: Cleaned metadata DataFrame with a datetime `collection_date` column.
        years: List of calendar years to include (e.g. [2023, 2024]).
        months: List of month integers to include (e.g. [1, 2, 3] for Q1).

    Returns:
        Filtered copy of df. The original is never mutated.

    Raises:
        ValueError: If `collection_date` column is missing or not datetime.
    """
    if "collection_date" not in df.columns:
        raise ValueError("DataFrame must have a 'collection_date' column")
    if not pd.api.types.is_datetime64_any_dtype(df["collection_date"]):
        raise ValueError("'collection_date' must be a datetime column")

    mask = (
        df["collection_date"].dt.year.isin(years)
        & df["collection_date"].dt.month.isin(months)
    )
    return df.loc[mask].copy()


def get_cumulative_count(df: pd.DataFrame) -> int:
    """Return the total number of sequences across all time.

    Args:
        df: Cleaned metadata DataFrame.

    Returns:
        Total row count.
    """
    return len(df)


def get_current_month_count(
    df: pd.DataFrame,
    reference_date: date | None = None,
) -> int:
    """Return the number of sequences collected in the reference calendar month.

    Args:
        df: Cleaned metadata DataFrame with datetime `collection_date`.
        reference_date: Date to treat as "now". Defaults to today.

    Returns:
        Count of rows whose collection_date falls in the same year+month as
        reference_date.
    """
    ref = reference_date or date.today()
    mask = (
        (df["collection_date"].dt.year == ref.year)
        & (df["collection_date"].dt.month == ref.month)
    )
    return int(mask.sum())


def get_delta_vs_previous_month(
    df: pd.DataFrame,
    reference_date: date | None = None,
) -> float:
    """Compute percentage change in sequence count vs. the prior calendar month.

    Args:
        df: Cleaned metadata DataFrame with datetime `collection_date`.
        reference_date: Date to treat as "now". Defaults to today.

    Returns:
        Percentage change as a float (e.g. 25.0 = +25%, -10.0 = −10%).
        Returns 0.0 when the previous month has zero sequences (avoids
        division by zero).
    """
    ref = reference_date or date.today()

    if ref.month == 1:
        prev_year, prev_month = ref.year - 1, 12
    else:
        prev_year, prev_month = ref.year, ref.month - 1

    current = get_current_month_count(df, ref)
    prev_mask = (
        (df["collection_date"].dt.year == prev_year)
        & (df["collection_date"].dt.month == prev_month)
    )
    previous = int(prev_mask.sum())

    if previous == 0:
        return 0.0
    return round((current - previous) / previous * 100, 1)
