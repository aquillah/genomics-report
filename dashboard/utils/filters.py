"""Pure filter functions for the dashboard sidebar.

These are stateless utilities — no reactive logic here. They are called
inside reactive.calc computations in app.py.
"""

from __future__ import annotations

import pandas as pd

from src.metadata import filter_by_period


def apply_filters(
    df: pd.DataFrame,
    years: list[int],
    months: list[int],
    virus_type: str | None = None,
) -> pd.DataFrame:
    """Apply all sidebar filter values to the base metadata DataFrame.

    Args:
        df: Full base metadata DataFrame (loaded once on startup).
        years: Selected year values from the checkbox group.
        months: Month integers from the slider range (e.g. [1, 2, 3]).
        virus_type: Selected virus type string, or None to include all types.

    Returns:
        Filtered DataFrame. Never mutates the input.
    """
    result = filter_by_period(df, years=years, months=months)
    if virus_type is not None:
        result = result[result["virus_type"] == virus_type].copy()
    return result
