"""Snakemake script: filter Auspice JSON by year/month and highlight new sequences.

Called by: workflow/rules/build_tree.smk
Inputs:    snakemake.input[0]           — tree_latest.json
Outputs:   snakemake.output[0]          — tree_filtered_{year}_{month}.json
Params:    snakemake.params.year        — int
           snakemake.params.months      — list[int]
           snakemake.params.highlight_color — hex str
Log:       snakemake.log[0]

TODO: Update input path to USHER-generated Auspice JSON once integrated.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(snakemake.scriptdir).parent.parent.parent))  # noqa: F821

from src.auspice_utils import (
    filter_auspice_by_date,
    highlight_new_sequences,
    load_auspice_json,
    save_auspice_json,
)


def main() -> None:
    """Entry point called by Snakemake."""
    input_path = Path(snakemake.input[0])    # noqa: F821
    output_path = Path(snakemake.output[0])  # noqa: F821
    log_path = Path(snakemake.log[0])        # noqa: F821

    year: int = snakemake.params.year               # noqa: F821
    months: list[int] = snakemake.params.months     # noqa: F821
    highlight_color: str = snakemake.params.highlight_color  # noqa: F821

    with log_path.open("w") as log:
        log.write(f"Loading Auspice JSON from {input_path}\n")
        tree = load_auspice_json(input_path)

        log.write(f"Filtering to year={year}, months={months}\n")
        filtered = filter_auspice_by_date(tree, years=[year], months=months)

        current_month = f"{year}-{months[-1]:02d}"
        log.write(f"Highlighting current-month sequences ({current_month})\n")
        highlighted = highlight_new_sequences(filtered, current_month, color=highlight_color)

        log.write(f"Saving filtered tree to {output_path}\n")
        save_auspice_json(highlighted, output_path)
        log.write("Done.\n")


main()
