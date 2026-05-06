"""Sequence count and lineage proportion calculations.

All functions are pure (no side effects, no I/O). They accept a cleaned
metadata DataFrame and return summary DataFrames ready for plotting.
"""

from __future__ import annotations

import pandas as pd


def yearly_counts(df: pd.DataFrame) -> pd.DataFrame:
    """Count sequences per calendar year across all virus types.

    Args:
        df: Cleaned metadata DataFrame with a datetime `collection_date` column.

    Returns:
        DataFrame with columns ['year', 'count'], sorted by year ascending.
        All years present in df are represented; no zero-fill for gaps.
    """
    return (
        df.assign(year=df["collection_date"].dt.year)
        .groupby("year", as_index=False)
        .size()
        .rename(columns={"size": "count"})
        .sort_values("year")
        .reset_index(drop=True)
    )


def monthly_counts(df: pd.DataFrame, year: int) -> pd.DataFrame:
    """Count sequences per month for a given calendar year.

    Args:
        df: Cleaned metadata DataFrame with a datetime `collection_date` column.
        year: The calendar year to filter to.

    Returns:
        DataFrame with columns ['month', 'count'] covering all 12 months.
        Months with no sequences are included with count=0.
    """
    filtered = df[df["collection_date"].dt.year == year]
    counts = (
        filtered.assign(month=filtered["collection_date"].dt.month)
        .groupby("month", as_index=False)
        .size()
        .rename(columns={"size": "count"})
    )
    all_months = pd.DataFrame({"month": range(1, 13)})
    result = all_months.merge(counts, on="month", how="left").fillna({"count": 0})
    result["count"] = result["count"].astype(int)
    return result


def lineage_proportions(
    df: pd.DataFrame,
    min_freq: float = 0.01,
) -> pd.DataFrame:
    """Compute the monthly proportion and count of each lineage.

    Lineages whose maximum proportion across all months is below `min_freq`
    are collapsed into an 'Other' category.

    Args:
        df: Cleaned metadata DataFrame with datetime `collection_date` and
            a `lineage` column.
        min_freq: Minimum frequency threshold (0–1). Lineages that never exceed
            this fraction in any single month are labelled 'Other'.

    Returns:
        DataFrame with columns:
            - year_month: pandas Period (YYYY-MM)
            - lineage: str
            - count: int (sequences in that month)
            - proportion: float (fraction of that month's total)
        Sorted by year_month ascending, then lineage.
    """
    work = df.copy()
    work["year_month"] = work["collection_date"].dt.to_period("M")

    monthly_totals = (
        work.groupby("year_month")["sample_id"].count().rename("total")
    )
    counts = (
        work.groupby(["year_month", "lineage"])["sample_id"]
        .count()
        .reset_index()
        .rename(columns={"sample_id": "count"})
        .merge(monthly_totals, on="year_month")
    )
    counts["proportion"] = counts["count"] / counts["total"]

    max_prop_per_lineage = counts.groupby("lineage")["proportion"].max()
    low_freq_lineages = max_prop_per_lineage[max_prop_per_lineage < min_freq].index
    counts["lineage"] = counts["lineage"].where(
        ~counts["lineage"].isin(low_freq_lineages), other="Other"
    )

    result = (
        counts.groupby(["year_month", "lineage"], as_index=False)
        .agg(count=("count", "sum"), proportion=("proportion", "sum"))
        .sort_values(["year_month", "lineage"])
        .reset_index(drop=True)
    )
    return result
