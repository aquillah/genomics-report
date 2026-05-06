You are a bioinformatics engineer and scientific dashboard designer.
Build a complete, reproducible genomic epidemiology surveillance 
system for respiratory viruses using the stack and structure below.

---

### STACK
- Reports:        Quarto (.qmd), Python (primary), R (where Python 
                  lacks support, e.g. ggtree, ape, treeio)
- Live Dashboard: Shiny for Python (shiny, shinywidgets, plotly)
- Tree Viewer:    Auspice / Nextstrain JSON (iframe embed or 
                  auspice.us deep link with pre-filtered JSON)
- Pipeline:       Snakemake (orchestrates cleaning → tree build 
                  → report render)
- Environment:    conda (environment.yml with pinned versions)

---

### PROJECT STRUCTURE
Use the standard bioinformatics layout:
  config/ | data/raw | data/processed | workflow/rules | 
  workflow/scripts/python | workflow/scripts/r | 
  report/sections | dashboard/modules | src/ | results/ | 
  logs/ | tests/

---

### REPORT SECTIONS (Quarto — report/index.qmd)
Render as self-contained HTML (and optionally PDF).
Parameters defined in config/config.yaml:
  - report_title, virus_type, default_year, default_month_range

Section 01 — Summary (01_summary.qmd)
  - Total cumulative sequences (all time) → large KPI card
  - Sequences this month (auto-detected from system date) → KPI card
  - Delta vs. previous month with % change and directional arrow
  - Breakdown table: sequences by virus type/subtype
  - Data source: data/processed/metadata_clean.tsv
  - Language: Python (pandas + great_tables or itables)

Section 02 — Sequence Submission Trends (02_sequence_trends.qmd)
  - Bar chart: sequences per YEAR (all time, with cumulative 
    line overlay)
  - Bar chart: sequences per MONTH within a selected year
  - Filters passed as Quarto parameters: year, month_range, 
    virus_type
  - For the static report: render selected year/month at build time
  - For the live dashboard: use PyShiny reactive inputs
  - Language: Python (plotly)
  - Colorblind-safe palette: Okabe-Ito

Section 03 — Lineage Distribution Over Time (03_lineage_distribution.qmd)
  - Stacked area chart: proportion (%) of each lineage per month
  - Toggle mode: proportion vs. absolute counts
  - Filter: year, month range, minimum frequency threshold 
    (e.g. hide lineages < 1%)
  - Annotate emergence of key variants from config/config.yaml
  - Consistent lineage color palette from config/lineage_colors.yaml
  - Language: Python (plotly)
  - If advanced smoothing or LOESS is needed: use R (ggplot2 → 
    plotly::ggplotly)

Section 04 — Phylogenetic Tree (04_phylogenetic_tree.qmd)
  - Input: data/processed/auspice/tree_latest.json 
    (Nextstrain Auspice v2 JSON format)
  - Pre-filter the Auspice JSON to selected year/month using 
    workflow/scripts/python/filter_auspice.py before rendering
  - Embed Auspice tree viewer using one of:
      Option A (preferred): iframe pointing to auspice.us/?d= 
        with a hosted or base64-encoded JSON
      Option B: serve Auspice locally and embed via iframe in 
        the Shiny dashboard
  - Tree tip coloring: by lineage (default), collection month, 
    or sampling location
  - Highlight current-month sequences with a distinct color 
    (defined in config)
  - Tooltip fields: sample_id, collection_date, lineage, location
  - Language: Python for JSON filtering; Auspice handles rendering

---

### LIVE DASHBOARD (dashboard/app.py — Shiny for Python)
Architecture: modular (one file per panel in dashboard/modules/)

Global sidebar filters (reactive, update all panels):
  - Year: multi-select checkbox or dropdown
  - Month range: dual-handle slider (Jan–Dec)
  - Virus type / subtype: dropdown
  - Minimum lineage frequency: numeric input (%)

Panels:
  1. Summary Cards  → modules/summary_cards.py
  2. Sequence Trends → modules/sequence_trends.py (plotly)
  3. Lineage Distribution → modules/lineage_plot.py (plotly)
  4. Phylogenetic Tree → modules/tree_viewer.py 
     (ui.HTML iframe embedding filtered Auspice JSON)

Data loading:
  - Load metadata_clean.tsv once on app startup with @reactive.calc
  - Cache filtered subsets using shiny's reactive framework
  - Reload data on a configurable interval or manual refresh button

Layout: use shiny.ui.page_sidebar() with bslib-style theming.
Theme: dark navy background, teal accents, IBM Plex Sans font.

---

### SNAKEMAKE PIPELINE (workflow/Snakefile)
Rules (in order):
  1. clean_metadata     → reads raw TSV, validates, outputs 
                          metadata_clean.tsv
  2. filter_auspice     → filters tree_latest.json by year/month, 
                          outputs filtered_tree.json
  3. render_report      → runs `quarto render report/index.qmd` 
                          with params from config.yaml
  4. all                → depends on rendered HTML + filtered JSON

Add benchmark: blocks and log: blocks to every rule.
Use conda: directives pointing to workflow/envs/*.yaml.

---

### SHARED UTILITIES (src/)
src/metadata.py
  - load_metadata(path) → pd.DataFrame
  - validate_metadata(df) → bool + error list
  - filter_by_period(df, years, months) → pd.DataFrame
  - get_current_month_count(df) → int
  - get_cumulative_count(df) → int
  - get_delta_vs_previous_month(df) → float (% change)

src/plots.py
  - plot_yearly_histogram(df) → plotly.Figure
  - plot_monthly_histogram(df, year) → plotly.Figure
  - plot_lineage_stacked_area(df, mode="proportion") → plotly.Figure
  All functions accept a color_map dict from lineage_colors.yaml.

src/auspice_utils.py
  - load_auspice_json(path) → dict
  - filter_auspice_by_date(auspice_dict, years, months) → dict
  - highlight_new_sequences(auspice_dict, current_month) → dict
  - save_auspice_json(auspice_dict, output_path)

---

### CONFIGURATION (config/config.yaml)
report_title: "Respiratory Virus Genomic Epidemiology Report"
virus_types: [SARS-CoV-2, Influenza-A, Influenza-B, RSV]
default_year: 2024
default_month_range: [1, 12]
min_lineage_frequency: 0.01
key_variants:
  - name: "XBB.1.5"
    date: "2023-01"
  - name: "JN.1"
    date: "2023-12"
highlight_color: "#ff6b6b"
new_sequence_color: "#00c9b1"

---

### ENVIRONMENT (environment.yml)
name: resp-genomic-epi
channels:
  - conda-forge
  - bioconda
dependencies:
  - python=3.11
  - r-base=4.3
  - quarto=1.4
  - snakemake=8.4
  - pandas=2.2
  - plotly=5.20
  - shiny=0.10          # shiny for python
  - biopython=1.83
  - augur=24.2          # nextstrain augur for tree building
  - r-ggplot2=3.5
  - r-ggtree=3.10
  - r-ape=5.7
  - r-treeio=1.26

---

### OUTPUT DELIVERABLES
1. results/reports/report_YYYY_MM.html  (self-contained)
2. results/reports/report_YYYY_MM.pdf   (optional, via WeasyPrint)
3. results/figures/*.png / *.svg        (all panels exported)
4. data/processed/auspice/filtered_tree_YYYY_MM.json
5. A running PyShiny dashboard (dashboard/app.py)

---

### REPRODUCIBILITY REQUIREMENTS
- All random seeds set explicitly
- All file paths read from config.yaml (no hardcoding)
- Report date auto-detected from system date unless overridden
- Every Snakemake rule has a log: and benchmark: block
- Tests in tests/ cover metadata loading, filtering, and stat 
  calculations (pytest)