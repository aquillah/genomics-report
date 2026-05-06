"""Standalone script: compute and save summary statistics from clean metadata.

This script is not directly invoked by a Snakemake rule — it is a utility
for exploratory analysis and CI validation. Import src.stats for pipeline use.

Usage:
    python workflow/scripts/python/compute_stats.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent))

from src.config import load_config
from src.metadata import load_metadata
from src.stats import lineage_proportions, monthly_counts, yearly_counts


def main() -> None:
    """Print summary statistics to stdout for the configured default year."""
    cfg = load_config()

    if not cfg.paths.clean_metadata.exists():
        print(f"Clean metadata not found: {cfg.paths.clean_metadata}", file=sys.stderr)
        print("Run the Snakemake pipeline first (clean_metadata rule).", file=sys.stderr)
        sys.exit(1)

    df = load_metadata(cfg.paths.clean_metadata)

    print("=== Yearly counts ===")
    print(yearly_counts(df).to_string(index=False))

    print(f"\n=== Monthly counts ({cfg.default_year}) ===")
    print(monthly_counts(df, cfg.default_year).to_string(index=False))

    print(f"\n=== Lineage proportions (min_freq={cfg.min_lineage_frequency}) ===")
    proportions = lineage_proportions(df, min_freq=cfg.min_lineage_frequency)
    print(proportions.head(20).to_string(index=False))


if __name__ == "__main__":
    main()
