"""Dashboard module: Lineage distribution over time panel.

Stacked area chart with proportion/absolute toggle.
"""

from __future__ import annotations

from shiny import module, reactive, ui
from shinywidgets import output_widget, render_widget

from src.config import load_config, load_lineage_colors
from src.plots import plot_lineage_stacked_area

cfg = load_config()
color_map = load_lineage_colors()


@module.ui
def lineage_plot_ui() -> ui.Tag:
    """UI fragment for the lineage distribution panel."""
    return ui.div(
        ui.h4("Lineage Distribution Over Time", style=f"color:{cfg.colors.accent}; padding:1rem 0"),
        ui.row(
            ui.column(4,
                ui.input_radio_buttons(
                    "mode",
                    "Display mode",
                    choices={"proportion": "Proportion (%)", "absolute": "Absolute counts"},
                    selected="proportion",
                    inline=True,
                ),
            ),
            ui.column(4,
                ui.input_numeric(
                    "min_freq_pct",
                    "Min. lineage frequency (%)",
                    value=int(cfg.min_lineage_frequency * 100),
                    min=0, max=50, step=1,
                ),
            ),
        ),
        output_widget("lineage_area"),
        style="padding:1rem",
    )


@module.server
def lineage_plot_server(input, output, session, filtered_data: reactive.calc) -> None:
    """Server logic for the lineage distribution panel.

    Args:
        filtered_data: Reactive calculation returning the filtered metadata DataFrame.
    """
    key_variants_raw = [
        {"name": kv.name, "annotation_date": kv.annotation_date}
        for kv in cfg.key_variants
    ]

    @render_widget
    def lineage_area():
        return plot_lineage_stacked_area(
            filtered_data(),
            mode=input.mode(),
            color_map=color_map,
            bg_color=cfg.colors.background,
            accent=cfg.colors.accent,
            min_freq=input.min_freq_pct() / 100,
            key_variants=key_variants_raw,
        )
