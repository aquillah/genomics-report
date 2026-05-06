"""Dashboard module: Sequence submission trends panel.

Displays yearly and monthly histogram Plotly figures, reactive to sidebar filters.
"""

from __future__ import annotations

from shiny import module, reactive, render, ui
from shinywidgets import output_widget, render_widget

from src.config import load_config, load_lineage_colors
from src.plots import plot_monthly_histogram, plot_yearly_histogram

cfg = load_config()
color_map = load_lineage_colors()


@module.ui
def sequence_trends_ui() -> ui.Tag:
    """UI fragment for the sequence trends panel."""
    return ui.div(
        ui.h4("Sequence Submission Trends", style=f"color:{cfg.colors.accent}; padding:1rem 0"),
        ui.h5("Submissions per Year"),
        output_widget("yearly_plot"),
        ui.hr(),
        ui.row(
            ui.column(3,
                ui.input_select(
                    "monthly_year",
                    "Select year for monthly view",
                    choices={str(y): str(y) for y in range(2020, cfg.report_date.year + 1)},
                    selected=str(cfg.default_year),
                ),
            ),
        ),
        ui.h5("Submissions per Month"),
        output_widget("monthly_plot"),
        style="padding:1rem",
    )


@module.server
def sequence_trends_server(input, output, session, filtered_data: reactive.calc) -> None:
    """Server logic for the sequence trends panel.

    Args:
        filtered_data: Reactive calculation returning the filtered metadata DataFrame.
    """

    @render_widget
    def yearly_plot():
        return plot_yearly_histogram(
            filtered_data(),
            color_map=color_map,
            bg_color=cfg.colors.background,
            accent=cfg.colors.accent,
        )

    @render_widget
    def monthly_plot():
        return plot_monthly_histogram(
            filtered_data(),
            year=int(input.monthly_year()),
            color_map=color_map,
            bg_color=cfg.colors.background,
            accent=cfg.colors.accent,
        )
