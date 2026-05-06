"""Standalone script: export lineage trend data to TSV for downstream use.

Writes a summary TSV to results/figures/lineage_trends.tsv.
Not directly invoked by a Snakemake rule — for exploratory use and CI.

Usage:
    python workflow/scripts/python/lineage_trends.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent))

from src.config import load_config
from src.metadata import load_metadata
from src.stats import lineage_proportions


def main() -> None:
    """Compute lineage proportions and write to TSV."""
    cfg = load_config()

    if not cfg.paths.clean_metadata.exists():
        print(f"Clean metadata not found: {cfg.paths.clean_metadata}", file=sys.stderr)
        sys.exit(1)

    df = load_metadata(cfg.paths.clean_metadata)
    proportions = lineage_proportions(df, min_freq=cfg.min_lineage_frequency)

    out_path = cfg.paths.figures_output / "lineage_trends.tsv"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    proportions.to_csv(out_path, sep="\t", index=False)
    print(f"Written: {out_path}")


if __name__ == "__main__":
    main()
