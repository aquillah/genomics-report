"""PyShiny live surveillance dashboard entry point.

Launch:
    shiny run dashboard/app.py --reload

Architecture: modular — one file per panel in dashboard/modules/.
Filters live exclusively in the sidebar here and are passed as reactive
computations to every module. Modules never define their own filters.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Make src/ importable when running from project root or dashboard/
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from shiny import App, reactive, ui

from dashboard.modules.lineage_plot import lineage_plot_server, lineage_plot_ui
from dashboard.modules.sequence_trends import sequence_trends_server, sequence_trends_ui
from dashboard.modules.summary_cards import summary_cards_server, summary_cards_ui
from dashboard.modules.tree_viewer import tree_viewer_server, tree_viewer_ui
from dashboard.utils.data_loader import load_base_data
from dashboard.utils.filters import apply_filters
from src.config import load_config

cfg = load_config()

# ── UI ────────────────────────────────────────────────────────────────────────

app_ui = ui.page_sidebar(
    ui.sidebar(
        ui.h5("Filters", style=f"color:{cfg.colors.accent}; margin-bottom:1rem"),

        ui.input_checkbox_group(
            "years",
            "Year",
            choices={str(y): str(y) for y in range(2020, cfg.report_date.year + 1)},
            selected=[str(cfg.default_year)],
        ),

        ui.input_slider(
            "month_range",
            "Month range",
            min=1,
            max=12,
            value=cfg.default_month_range,
            step=1,
            ticks=True,
        ),

        ui.input_select(
            "virus_type",
            "Virus type",
            choices={"All": "All"} | {v: v for v in cfg.virus_types},
            selected="All",
        ),

        ui.input_numeric(
            "min_freq",
            "Min. lineage frequency (%)",
            value=int(cfg.min_lineage_frequency * 100),
            min=0,
            max=50,
            step=1,
        ),

        ui.hr(),
        ui.input_action_button("refresh", "Refresh data", class_="btn-sm"),

        width=280,
    ),

    ui.navset_tab(
        ui.nav_panel("Summary",              summary_cards_ui("summary")),
        ui.nav_panel("Sequence Trends",      sequence_trends_ui("trends")),
        ui.nav_panel("Lineage Distribution", lineage_plot_ui("lineage")),
        ui.nav_panel("Phylogenetic Tree",    tree_viewer_ui("tree")),
    ),

    title=cfg.report_title,
    fillable=True,
)


# ── Server ────────────────────────────────────────────────────────────────────

def server(input, output, session):  # noqa: A002
    """Main server function. Owns all reactive filter state."""

    _refresh_counter = reactive.value(0)

    @reactive.effect
    @reactive.event(input.refresh)
    def _on_refresh():
        _refresh_counter.set(_refresh_counter() + 1)

    @reactive.calc
    def base_df():
        _refresh_counter()    # take dependency so refresh triggers reload
        return load_base_data()

    @reactive.calc
    def filtered_data():
        years = [int(y) for y in input.years()]
        months = list(range(input.month_range()[0], input.month_range()[1] + 1))
        virus_type = input.virus_type() if input.virus_type() != "All" else None
        min_freq = input.min_freq() / 100
        return apply_filters(
            base_df(),
            years=years,
            months=months,
            virus_type=virus_type,
        )

    summary_cards_server("summary",  filtered_data=filtered_data)
    sequence_trends_server("trends", filtered_data=filtered_data)
    lineage_plot_server("lineage",   filtered_data=filtered_data)
    tree_viewer_server("tree",       filtered_data=filtered_data)


app = App(app_ui, server, static_assets=Path(__file__).parent / "www")
