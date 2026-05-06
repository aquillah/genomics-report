# CLAUDE.md — Respiratory Virus Genomic Epidemiology Report

> This file provides Claude Code with full context about this project.
> Read it entirely before writing, editing, or refactoring any code.

---

## Project Overview

This is a **reproducible genomic epidemiology surveillance system** for
respiratory viruses (SARS-CoV-2, Influenza A/B, RSV). It produces two
complementary outputs from a single data pipeline:

1. **Monthly static report** — rendered via Quarto (.qmd), combining
   Python (primary) and R (where Python lacks support), exported as
   self-contained HTML and optionally PDF.
2. **Live surveillance dashboard** — a Shiny for Python (PyShiny) app
   with reactive filters updating all panels simultaneously.

The phylogenetic tree is visualized using **Auspice / Nextstrain JSON**
format, embedded as an iframe in both outputs.

---

## Stack

| Layer | Technology | Notes |
|---|---|---|
| Report rendering | Quarto 1.4+ | `.qmd` files, parameterized via `config.yaml` |
| Data wrangling | Python 3.11 (pandas 2.2) | Primary language |
| Statistical / tree plots | R 4.3 (ggtree, ape, ggplot2) | Only where Python is insufficient |
| Live dashboard | Shiny for Python 0.10+ | PyShiny, not R Shiny |
| Tree visualization | Auspice (Nextstrain JSON v2) | Iframe embed or auspice.us link |
| Pipeline orchestration | Snakemake 8.4 | Full DAG from raw data to rendered report |
| Environment | conda (environment.yml) | All versions pinned |
| Testing | pytest | Covers metadata, filtering, stats |

---

## Project Structure

```
respiratory-genomic-epi/
│
├── CLAUDE.md                        ← you are here
├── README.md
├── environment.yml
├── .gitignore
│
├── config/
│   ├── config.yaml                  # all parameters live here — no hardcoding
│   ├── samples.tsv                  # sample metadata index
│   └── lineage_colors.yaml          # consistent palette across all outputs
│
├── data/
│   ├── raw/                         # read-only after ingestion
│   │   └── sequences_metadata.tsv
│   ├── processed/
│   │   ├── metadata_clean.tsv
│   │   └── auspice/
│   │       ├── tree_latest.json     # full Nextstrain Auspice v2 JSON
│   │       └── tree_filtered_*.json # filtered by year/month (generated)
│   └── external/                    # GISAID exports, reference data
│
├── workflow/
│   ├── Snakefile                    # entry point — defines rule all
│   ├── rules/
│   │   ├── clean_metadata.smk
│   │   ├── build_tree.smk           # augur pipeline → auspice JSON
│   │   └── render_report.smk
│   ├── scripts/
│   │   ├── python/
│   │   │   ├── clean_metadata.py
│   │   │   ├── compute_stats.py
│   │   │   ├── lineage_trends.py
│   │   │   └── filter_auspice.py
│   │   └── r/
│   │       ├── plot_tree.R
│   │       └── render_helpers.R
│   └── envs/
│       ├── python.yaml
│       └── r.yaml
│
├── report/
│   ├── _quarto.yml                  # global Quarto config
│   ├── index.qmd                    # main entry point — assembles sections
│   ├── sections/
│   │   ├── 01_summary.qmd
│   │   ├── 02_sequence_trends.qmd
│   │   ├── 03_lineage_distribution.qmd
│   │   └── 04_phylogenetic_tree.qmd
│   └── assets/
│       ├── styles.css
│       └── logo.png
│
├── dashboard/
│   ├── app.py                       # PyShiny entry point
│   ├── modules/
│   │   ├── summary_cards.py
│   │   ├── sequence_trends.py
│   │   ├── lineage_plot.py
│   │   └── tree_viewer.py           # Auspice iframe embed
│   ├── utils/
│   │   ├── data_loader.py
│   │   └── filters.py
│   └── www/
│       └── styles.css
│
├── src/                             # shared logic — used by BOTH report and dashboard
│   ├── __init__.py
│   ├── metadata.py
│   ├── stats.py
│   ├── plots.py
│   └── auspice_utils.py
│
├── results/
│   ├── reports/                     # report_YYYY_MM.html / .pdf
│   └── figures/                     # PNG/SVG panel exports
│
├── logs/
├── benchmarks/
└── tests/
    ├── test_metadata.py
    ├── test_stats.py
    └── test_filters.py
```

---

## Coding Conventions

### General

- **Python style:** PEP 8. Use `black` for formatting, `ruff` for linting.
- **R style:** tidyverse style guide. Use `styler` for formatting.
- **Type hints required** on all Python functions.
- **Docstrings required** on all functions — Google style format.
- **No hardcoded paths, dates, or parameters.** Everything reads from
  `config/config.yaml` via a config loader at `src/config.py`.
- **Random seeds** must be set explicitly wherever randomness is involved.

### Python

```python
# Always use pathlib — never os.path string joins
from pathlib import Path

# Always annotate return types
def filter_by_period(df: pd.DataFrame, years: list[int], months: list[int]) -> pd.DataFrame:
    """
    Filter metadata to a specific year/month window.

    Args:
        df: Cleaned metadata DataFrame with a `collection_date` column (datetime).
        years: List of years to include (e.g. [2023, 2024]).
        months: List of month integers to include (e.g. [1, 6] for Jan–Jun).

    Returns:
        Filtered DataFrame, never mutates the input.

    Raises:
        ValueError: If `collection_date` column is missing or not datetime.
    """
```

### R

```r
# Use explicit package namespacing
ggtree::ggtree(tree) +
  ggtree::geom_tiplab(aes(color = lineage))

# Document every function with roxygen2
#' Filter phylogenetic tree tips by date range
#'
#' @param tree A phylo object (ape)
#' @param start_date Character, format "YYYY-MM"
#' @param end_date Character, format "YYYY-MM"
#' @return A pruned phylo object
filter_tree_tips <- function(tree, start_date, end_date) { ... }
```

### Quarto

- Each section is a **separate `.qmd` file** under `report/sections/`.
- All sections are assembled via `{{< include sections/01_summary.qmd >}}`
  in `report/index.qmd`.
- Parameters come from `config/config.yaml` — accessed via
  `params:` in the YAML front matter and `config` object in Python chunks.
- Python chunks use `#| label:`, `#| echo: false`, `#| warning: false`.
- R chunks are used **only** when a section requires ggtree, ape, or
  ggplot2-based outputs. Mark them clearly with a comment:
  `# NOTE: R chunk — Python equivalent not available for this plot.`

### PyShiny Dashboard

- Each panel is a **separate module** in `dashboard/modules/`.
- All modules follow the PyShiny module pattern:
  `module_ui(id)` and `module_server(id, filtered_data)`.
- Data is loaded **once** on startup using `@reactive.calc` in
  `dashboard/utils/data_loader.py`.
- Filters live exclusively in the sidebar of `app.py` and are passed
  as reactive inputs to every module — modules never define their own filters.
- The Auspice tree viewer (`modules/tree_viewer.py`) embeds a filtered
  Auspice JSON using `ui.HTML()` with an iframe pointing to auspice.us
  or a locally served Auspice instance.

---

## Data Contracts

### `data/raw/sequences_metadata.tsv`
Required columns (validate on load — fail loudly if missing):

| Column | Type | Description |
|---|---|---|
| `sample_id` | str | Unique sequence identifier |
| `collection_date` | datetime (YYYY-MM-DD) | Sample collection date |
| `lineage` | str | Assigned lineage/variant (e.g. JN.1, H3N2) |
| `location` | str | Sampling location (city/region/country) |
| `virus_type` | str | One of: SARS-CoV-2, Influenza-A, Influenza-B, RSV |
| `submitter` | str | Submitting lab or institution |

### `data/processed/auspice/tree_latest.json`
Must be **Nextstrain Auspice v2 JSON format**. Required node attributes:

- `name` — matches `sample_id` in metadata
- `node_attrs.num_date` — decimal year (used for date filtering)
- `node_attrs.lineage` or `node_attrs.clade_membership` — for tip coloring
- `node_attrs.location` — sampling location

The script `workflow/scripts/python/filter_auspice.py` filters this JSON
by year/month and outputs `tree_filtered_YYYY_MM.json` to
`data/processed/auspice/`. **Never modify tree_latest.json in place.**

---

## Shared Utilities (`src/`)

These modules are imported by **both** the Quarto report (via Python chunks)
and the PyShiny dashboard. Keep them stateless and free of UI logic.

### `src/metadata.py`
```
load_metadata(path)               → pd.DataFrame
validate_metadata(df)             → tuple[bool, list[str]]
filter_by_period(df, years, months) → pd.DataFrame
get_cumulative_count(df)          → int
get_current_month_count(df)       → int
get_delta_vs_previous_month(df)   → float  # percentage change
```

### `src/stats.py`
```
yearly_counts(df)                 → pd.DataFrame
monthly_counts(df, year)          → pd.DataFrame
lineage_proportions(df, min_freq) → pd.DataFrame
```

### `src/plots.py`
```
plot_yearly_histogram(df, color_map)           → plotly.Figure
plot_monthly_histogram(df, year, color_map)    → plotly.Figure
plot_lineage_stacked_area(df, mode, color_map) → plotly.Figure
# mode: "proportion" | "absolute"
```

All plot functions accept a `color_map: dict[str, str]` argument loaded
from `config/lineage_colors.yaml`. **Never use hardcoded hex colors.**

### `src/auspice_utils.py`
```
load_auspice_json(path)                           → dict
filter_auspice_by_date(tree, years, months)       → dict
highlight_new_sequences(tree, current_month, color) → dict
save_auspice_json(tree, output_path)
```

---

## Snakemake Rules

Every rule **must** include `log:` and `benchmark:` blocks.
Use `conda:` directives pointing to `workflow/envs/*.yaml`.

```python
rule clean_metadata:
    input:  "data/raw/sequences_metadata.tsv"
    output: "data/processed/metadata_clean.tsv"
    log:    "logs/clean_metadata.log"
    benchmark: "benchmarks/clean_metadata.tsv"
    conda:  "workflow/envs/python.yaml"
    script: "workflow/scripts/python/clean_metadata.py"
```

The `rule all` target depends on:
1. `results/reports/report_{YEAR}_{MONTH}.html`
2. `data/processed/auspice/tree_filtered_{YEAR}_{MONTH}.json`

Date wildcards are resolved from `config/config.yaml` at runtime.

---

## Configuration (`config/config.yaml`)

```yaml
report_title: "Respiratory Virus Genomic Epidemiology Report"
virus_types:
  - SARS-CoV-2
  - Influenza-A
  - Influenza-B
  - RSV
default_year: 2024
default_month_range: [1, 12]
min_lineage_frequency: 0.01       # hide lineages below 1%
key_variants:
  - name: "XBB.1.5"
    annotation_date: "2023-01"
  - name: "JN.1"
    annotation_date: "2023-12"
colors:
  highlight: "#ff6b6b"            # emerging/alert lineages
  new_sequence: "#00c9b1"         # current-month sequences in tree
  background: "#0f1923"           # dashboard background
  accent: "#00c9b1"               # primary UI accent
```

**Claude must never read parameters directly from the file system at
code-writing time.** Always write code that reads `config.yaml` at
runtime using `src/config.py`.

---

## Visualization Standards

- **Color palette:** Okabe-Ito (colorblind-safe) for lineage bars.
  Extended palette from `config/lineage_colors.yaml` for named lineages.
- **Typography:** IBM Plex Sans (display), Source Sans 3 (body),
  IBM Plex Mono (sample IDs and metadata labels).
- **Theme:** Dark navy (`#0f1923`) background, teal (`#00c9b1`) accent,
  coral (`#ff6b6b`) for alerts and emerging lineages.
- **Plotly figures** must set `template="plotly_dark"` and override
  with project colors. Never use the default Plotly template.
- **All figures exported** to `results/figures/` as both PNG (300 dpi)
  and SVG after rendering.

---

## Testing

Run all tests with:
```bash
pytest tests/ -v --tb=short
```

Test coverage requirements:
- `test_metadata.py` — load, validate, filter, delta calculation
- `test_stats.py` — yearly/monthly counts, lineage proportions
- `test_filters.py` — auspice JSON filtering by date range

Tests use fixture data in `tests/fixtures/` (small synthetic TSV and
JSON files — never real patient data). Fixtures are version-controlled.

---

## Git Conventions

Commit message format (Conventional Commits):
```
feat: add monthly histogram with cumulative overlay
fix: correct lineage proportion calculation for low-frequency cutoff
docs: update Auspice embed instructions in README
refactor: extract shared filter logic into src/metadata.py
test: add fixture for malformed Auspice JSON
```

Branch strategy:
- `main` — stable, always renderable
- `dev` — integration branch
- `feat/<name>` — feature branches, PR into dev

Never commit to `main` directly.

---

## What NOT to Do

- ❌ Do not hardcode any date, path, color, or parameter — always read
  from `config/config.yaml`.
- ❌ Do not use R where Python (pandas, plotly) is sufficient.
- ❌ Do not modify `data/raw/` files — they are read-only after ingestion.
- ❌ Do not modify `data/processed/auspice/tree_latest.json` in place —
  always write filtered outputs to new files.
- ❌ Do not define filters inside dashboard modules — filters belong
  exclusively in the sidebar of `dashboard/app.py`.
- ❌ Do not use `os.path` — always use `pathlib.Path`.
- ❌ Do not commit large files (FASTQ, BAM, full FASTA) — use `.gitignore`.
- ❌ Do not write Quarto sections longer than ~150 lines — split into
  sub-sections or helper scripts if needed.
- ❌ Do not use Streamlit — this project uses PyShiny for the dashboard.

---

## Useful Commands

```bash
# Set up environment
conda env create -f environment.yml
conda activate resp-genomic-epi

# Run full pipeline
snakemake --cores 8 --use-conda

# Run pipeline for a specific month
snakemake --cores 8 --use-conda --config default_year=2024 default_month_range=[3,3]

# Render Quarto report only
quarto render report/index.qmd

# Launch PyShiny dashboard locally
shiny run dashboard/app.py --reload

# Run tests
pytest tests/ -v

# Lint Python
ruff check src/ workflow/scripts/python/ dashboard/
black --check src/ workflow/scripts/python/ dashboard/

# Format R
Rscript -e "styler::style_dir('workflow/scripts/r/')"
```

---

## Contact & Ownership

Update this section with your team details:

```
Project lead:   [name]
Maintainer:     [name]
Institution:    [institution]
Data contact:   [name / email for sequencing metadata queries]
Last updated:   [YYYY-MM-DD]
```