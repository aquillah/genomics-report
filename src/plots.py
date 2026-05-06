"""Plotly figure factories for all report and dashboard panels.

Each function accepts a cleaned metadata DataFrame plus a color_map dict
loaded from config/lineage_colors.yaml. Colors are never hardcoded here.
"""

from __future__ import annotations

import calendar

import pandas as pd
import plotly.graph_objects as go

from src.stats import yearly_counts, monthly_counts, lineage_proportions

_FONT_FAMILY = "IBM Plex Sans, Source Sans 3, sans-serif"
_OKABE_ITO = [
    "#E69F00", "#56B4E9", "#009E73", "#F0E442",
    "#0072B2", "#D55E00", "#CC79A7", "#000000",
]


def _apply_theme(
    fig: go.Figure,
    bg_color: str,
    accent: str,    # noqa: ARG001 — reserved for future grid/axis accent
) -> go.Figure:
    """Apply the project dark theme to a Plotly figure.

    Args:
        fig: Figure to style (mutated in place).
        bg_color: Background hex color.
        accent: Primary accent hex color.

    Returns:
        The same figure with theme applied.
    """
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=bg_color,
        plot_bgcolor=bg_color,
        font=dict(family=_FONT_FAMILY, color="#e8eaf0"),
        margin=dict(l=48, r=24, t=56, b=48),
    )
    return fig


def plot_yearly_histogram(
    df: pd.DataFrame,
    color_map: dict[str, str],
    bg_color: str = "#0f1923",
    accent: str = "#00c9b1",
) -> go.Figure:
    """Bar chart of sequences per year with a right-axis cumulative line overlay.

    Args:
        df: Cleaned metadata DataFrame with datetime `collection_date`.
        color_map: Lineage-to-color mapping (not used for bar color here;
            passed for API consistency across all plot functions).
        bg_color: Background color from config.colors.background.
        accent: Bar fill color from config.colors.accent.

    Returns:
        Plotly Figure with dual y-axes (count left, cumulative right).
    """
    counts = yearly_counts(df)
    counts["cumulative"] = counts["count"].cumsum()

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=counts["year"],
        y=counts["count"],
        name="Sequences / year",
        marker_color=accent,
    ))
    fig.add_trace(go.Scatter(
        x=counts["year"],
        y=counts["cumulative"],
        name="Cumulative",
        mode="lines+markers",
        line=dict(color="#ff6b6b", width=2),
        yaxis="y2",
    ))
    fig.update_layout(
        title="Sequences Submitted per Year",
        xaxis=dict(title="Year", dtick=1),
        yaxis=dict(title="Count / year"),
        yaxis2=dict(
            title="Cumulative count",
            overlaying="y",
            side="right",
            showgrid=False,
        ),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    return _apply_theme(fig, bg_color, accent)


def plot_monthly_histogram(
    df: pd.DataFrame,
    year: int,
    color_map: dict[str, str],
    bg_color: str = "#0f1923",
    accent: str = "#00c9b1",
) -> go.Figure:
    """Bar chart of sequences per month within a single calendar year.

    Args:
        df: Cleaned metadata DataFrame with datetime `collection_date`.
        year: Calendar year to display.
        color_map: Lineage-to-color mapping (passed for API consistency).
        bg_color: Background color.
        accent: Bar fill color.

    Returns:
        Plotly Figure with 12 monthly bars.
    """
    counts = monthly_counts(df, year)
    month_labels = [calendar.month_abbr[m] for m in counts["month"]]

    fig = go.Figure(go.Bar(
        x=month_labels,
        y=counts["count"],
        marker_color=accent,
        name=str(year),
    ))
    fig.update_layout(
        title=f"Sequences Submitted per Month — {year}",
        xaxis_title="Month",
        yaxis_title="Count",
    )
    return _apply_theme(fig, bg_color, accent)


def plot_lineage_stacked_area(
    df: pd.DataFrame,
    mode: str = "proportion",
    color_map: dict[str, str] | None = None,
    bg_color: str = "#0f1923",
    accent: str = "#00c9b1",
    min_freq: float = 0.01,
    key_variants: list[dict] | None = None,
) -> go.Figure:
    """Stacked area chart of lineage distribution over time.

    Args:
        df: Cleaned metadata DataFrame with datetime `collection_date` and
            `lineage` columns.
        mode: Display mode — "proportion" (0–1 stacked) or "absolute" (raw counts).
        color_map: Lineage-to-color mapping from lineage_colors.yaml. Lineages
            absent from the map are assigned Okabe-Ito colors in order.
        bg_color: Background color.
        accent: Accent color (reserved for API consistency).
        min_freq: Minimum lineage frequency threshold passed to lineage_proportions.
        key_variants: List of dicts with 'name' and 'annotation_date' ("YYYY-MM")
            for vertical annotation lines. Pass config.key_variants.

    Returns:
        Plotly Figure with one stacked area trace per lineage.

    Raises:
        ValueError: If mode is not "proportion" or "absolute".
    """
    if mode not in ("proportion", "absolute"):
        raise ValueError(f"mode must be 'proportion' or 'absolute', got '{mode!r}'")

    proportions = lineage_proportions(df, min_freq=min_freq)
    y_col = "proportion" if mode == "proportion" else "count"
    color_map = color_map or {}

    fig = go.Figure()
    for i, lin in enumerate(sorted(proportions["lineage"].unique())):
        subset = proportions[proportions["lineage"] == lin]
        color = color_map.get(lin, _OKABE_ITO[i % len(_OKABE_ITO)])
        fig.add_trace(go.Scatter(
            x=subset["year_month"].astype(str),
            y=subset[y_col],
            name=lin,
            mode="lines",
            stackgroup="one",
            fillcolor=color,
            line=dict(color=color, width=0.5),
            hovertemplate=f"{lin}: %{{y:.1%}}<extra></extra>" if mode == "proportion"
                          else f"{lin}: %{{y}}<extra></extra>",
        ))

    for variant in (key_variants or []):
        fig.add_vline(
            x=variant["annotation_date"],
            line_dash="dash",
            line_color="#ff6b6b",
            annotation_text=variant["name"],
            annotation_position="top left",
            annotation_font_color="#ff6b6b",
        )

    y_title = "Proportion" if mode == "proportion" else "Count"
    fig.update_layout(
        title="Lineage Distribution Over Time",
        xaxis_title="Month",
        yaxis_title=y_title,
        legend=dict(orientation="v", yanchor="top", y=1, xanchor="left", x=1.02),
    )
    return _apply_theme(fig, bg_color, accent)
