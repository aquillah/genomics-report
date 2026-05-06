"""Snakemake script: validate and clean raw sequences_metadata.tsv.

Called by: workflow/rules/clean_metadata.smk
Inputs:    snakemake.input[0]  — raw metadata TSV
Outputs:   snakemake.output[0] — cleaned metadata TSV
Log:       snakemake.log[0]
"""

from __future__ import annotations

import sys
from pathlib import Path

# Add project root to path so src/ is importable
sys.path.insert(0, str(Path(snakemake.scriptdir).parent.parent.parent))  # noqa: F821

from src.metadata import load_metadata, validate_metadata


def main() -> None:
    """Entry point called by Snakemake."""
    input_path = Path(snakemake.input[0])    # noqa: F821
    output_path = Path(snakemake.output[0])  # noqa: F821
    log_path = Path(snakemake.log[0])        # noqa: F821

    with log_path.open("w") as log:
        log.write(f"Loading metadata from {input_path}\n")
        df = load_metadata(input_path)
        log.write(f"Loaded {len(df)} rows\n")

        is_valid, errors = validate_metadata(df)
        if not is_valid:
            for err in errors:
                log.write(f"ERROR: {err}\n")
            raise ValueError(
                f"Metadata validation failed with {len(errors)} error(s). "
                f"See {log_path} for details."
            )

        log.write(f"Validation passed. Writing {len(df)} rows to {output_path}\n")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_path, sep="\t", index=False)
        log.write("Done.\n")


main()
