"""Data loading utilities for the PyShiny dashboard.

load_base_data() is called once on startup (and again on manual refresh).
The result is wrapped in a reactive.calc in app.py — do not call this
function from inside a module; pass filtered_data as a reactive argument.
"""

from __future__ import annotations

import pandas as pd

from src.config import load_config
from src.metadata import load_metadata, validate_metadata


def load_base_data() -> pd.DataFrame:
    """Load the cleaned metadata TSV from the path in config.yaml.

    Returns:
        Full metadata DataFrame with collection_date as datetime.

    Raises:
        FileNotFoundError: If metadata_clean.tsv does not yet exist.
            Run `snakemake --cores 4 --use-conda` to generate it.
        ValueError: If the loaded data fails validation.
    """
    cfg = load_config()
    df = load_metadata(cfg.paths.clean_metadata)

    is_valid, errors = validate_metadata(df)
    if not is_valid:
        raise ValueError(
            f"Loaded metadata failed validation:\n" + "\n".join(errors)
        )
    return df
