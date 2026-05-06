"""Dashboard module: Phylogenetic tree viewer panel.

TODO: Embed Auspice v2 JSON via iframe once UCSC USHER integration is complete.
      Two options (choose when implementing):
        Option A — auspice.us/?d=<public-url>  (requires hosted JSON)
        Option B — local Auspice server at localhost:4000 (requires npm + auspice)

For now this panel shows a placeholder with the path of the filtered JSON
that would be embedded once the tree is available.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from shiny import module, reactive, render, ui

from src.config import load_config

cfg = load_config()


@module.ui
def tree_viewer_ui() -> ui.Tag:
    """UI fragment for the phylogenetic tree panel."""
    return ui.div(
        ui.h4("Phylogenetic Tree", style=f"color:{cfg.colors.accent}; padding:1rem 0"),
        ui.output_ui("tree_content"),
        style="padding:1rem",
    )


@module.server
def tree_viewer_server(input, output, session, filtered_data: reactive.calc) -> None:
    """Server logic for the tree viewer panel.

    Args:
        filtered_data: Reactive calculation returning the filtered metadata DataFrame.
    """

    @render.ui
    def tree_content() -> ui.Tag:
        # Determine which filtered JSON would correspond to the current filter state
        # (the Snakemake pipeline writes this file)
        df: pd.DataFrame = filtered_data()
        if df.empty:
            year, month = cfg.default_year, cfg.report_date.month
        else:
            latest = df["collection_date"].max()
            year, month = latest.year, latest.month

        filtered_path = (
            Path("data/processed/auspice")
            / f"tree_filtered_{year}_{month:02d}.json"
        )

        if filtered_path.exists():
            # TODO: Replace with real Auspice iframe embed
            # Option A: auspice_url = f"https://auspice.us/fetch?url=<hosted-url>"
            # Option B: auspice_url = "http://localhost:4000"
            return ui.div(
                ui.p(
                    f"Filtered tree available: {filtered_path}",
                    style=f"color:{cfg.colors.accent}",
                ),
                ui.p(
                    "TODO: Embed Auspice iframe once USHER integration is complete.",
                    style=f"color:{cfg.colors.text_secondary}",
                ),
                # ui.HTML(f'<iframe src="{auspice_url}" width="100%" height="700px"
                #          style="border:none; border-radius:8px;"></iframe>'),
                style=(
                    f"background:{cfg.colors.background}; border:2px dashed {cfg.colors.accent};"
                    "border-radius:8px; padding:2rem; text-align:center"
                ),
            )
        return ui.div(
            ui.p("Tree not yet available.", style=f"color:{cfg.colors.highlight}"),
            ui.p(
                f"Expected: {filtered_path}",
                style=f"color:{cfg.colors.text_secondary}; font-size:0.85rem",
            ),
            ui.p(
                "Run: snakemake --cores 4 --use-conda",
                style=f"color:{cfg.colors.text_secondary}; font-family:monospace",
            ),
            style=(
                f"background:{cfg.colors.background}; border:2px dashed {cfg.colors.highlight};"
                "border-radius:8px; padding:2rem; text-align:center"
            ),
        )
