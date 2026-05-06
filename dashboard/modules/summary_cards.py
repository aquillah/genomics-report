"""Dashboard module: Summary KPI cards panel.

Displays cumulative count, current-month count, and delta vs. previous month.
Data flows in via the filtered_data reactive argument from app.py.
"""

from __future__ import annotations

from shiny import module, reactive, render, ui

from src.config import load_config
from src.metadata import (
    get_cumulative_count,
    get_current_month_count,
    get_delta_vs_previous_month,
)

cfg = load_config()


@module.ui
def summary_cards_ui() -> ui.Tag:
    """UI fragment for the summary cards panel."""
    return ui.div(
        ui.h4("Surveillance Summary", style=f"color:{cfg.colors.accent}; padding:1rem 0"),
        ui.layout_columns(
            ui.value_box(
                "Total sequences",
                ui.output_text("total_count"),
                theme="bg-gradient-teal-cyan",
            ),
            ui.value_box(
                "Sequences this month",
                ui.output_text("current_month_count"),
                theme="bg-gradient-teal-cyan",
            ),
            ui.value_box(
                "vs. previous month",
                ui.output_ui("delta_display"),
                theme="bg-gradient-teal-cyan",
            ),
            col_widths=[4, 4, 4],
        ),
        ui.hr(),
        ui.h5("Breakdown by Virus Type"),
        ui.output_table("virus_type_table"),
        class_="summary-panel",
        style="padding:1rem",
    )


@module.server
def summary_cards_server(input, output, session, filtered_data: reactive.calc) -> None:
    """Server logic for the summary cards panel.

    Args:
        filtered_data: Reactive calculation returning the filtered metadata DataFrame.
    """

    @render.text
    def total_count() -> str:
        return f"{get_cumulative_count(filtered_data()):,}"

    @render.text
    def current_month_count() -> str:
        return f"{get_current_month_count(filtered_data(), cfg.report_date):,}"

    @render.ui
    def delta_display() -> ui.Tag:
        delta = get_delta_vs_previous_month(filtered_data(), cfg.report_date)
        sign = "+" if delta >= 0 else ""
        color = cfg.colors.accent if delta >= 0 else cfg.colors.highlight
        return ui.span(
            f"{sign}{delta:.1f}%",
            style=f"color:{color}; font-size:1.5rem; font-weight:700",
        )

    @render.table
    def virus_type_table():
        df = filtered_data()
        return (
            df.groupby("virus_type")["sample_id"]
            .count()
            .reset_index()
            .rename(columns={"sample_id": "Sequences", "virus_type": "Virus type"})
            .sort_values("Sequences", ascending=False)
            .assign(**{"% of total": lambda x: (x["Sequences"] / x["Sequences"].sum() * 100).round(1)})
        )
