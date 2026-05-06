respiratory-genomic-epi/
│
├── README.md
├── environment.yml                  # conda env: python + r-base + quarto
├── .gitignore
│
├── config/
│   ├── config.yaml                  # report title, date defaults, virus list
│   ├── samples.tsv                  # sample metadata index
│   └── lineage_colors.yaml          # consistent color palette across all outputs
│
├── data/
│   ├── raw/                         # never modified after download
│   │   └── sequences_metadata.tsv
│   ├── processed/                   # cleaned/filtered outputs
│   │   ├── metadata_clean.tsv
│   │   └── auspice/
│   │       └── tree_latest.json     # Nextstrain Auspice JSON
│   └── external/                    # reference data, GISAID exports, etc.
│
├── workflow/
│   ├── Snakefile                    # orchestrates full pipeline
│   ├── rules/
│   │   ├── clean_metadata.smk
│   │   ├── build_tree.smk           # augur pipeline → auspice JSON
│   │   └── render_report.smk        # triggers Quarto render
│   ├── scripts/
│   │   ├── python/
│   │   │   ├── clean_metadata.py
│   │   │   ├── compute_stats.py     # cumulative counts, monthly stats
│   │   │   ├── lineage_trends.py    # lineage distribution over time
│   │   │   └── filter_auspice.py   # filter auspice JSON by year/month
│   │   └── r/
│   │       ├── plot_tree.R          # ggtree fallback if needed
│   │       └── render_helpers.R
│   └── envs/
│       ├── python.yaml
│       └── r.yaml
│
├── report/
│   ├── index.qmd                    # main Quarto report (entry point)
│   ├── sections/
│   │   ├── 01_summary.qmd           # KPI cards: cumulative + current month
│   │   ├── 02_sequence_trends.qmd   # histograms by year/month
│   │   ├── 03_lineage_distribution.qmd
│   │   └── 04_phylogenetic_tree.qmd # embeds Auspice iframe or widget
│   ├── _quarto.yml                  # global Quarto config (theme, format)
│   └── assets/
│       ├── styles.css
│       └── logo.png
│
├── dashboard/                       # Shiny for Python live app
│   ├── app.py                       # main PyShiny entry point
│   ├── modules/
│   │   ├── summary_cards.py
│   │   ├── sequence_trends.py
│   │   ├── lineage_plot.py
│   │   └── tree_viewer.py           # Auspice iframe embed module
│   ├── utils/
│   │   ├── data_loader.py
│   │   └── filters.py
│   └── www/
│       └── styles.css
│
├── src/                             # shared analysis logic (used by both)
│   ├── __init__.py
│   ├── metadata.py                  # load, validate, filter metadata
│   ├── stats.py                     # sequence count calculations
│   ├── plots.py                     # plotly figure factories
│   └── auspice_utils.py             # parse/filter auspice JSON
│
├── results/
│   ├── reports/                     # rendered HTML/PDF Quarto outputs
│   └── figures/                     # exported PNG/SVG plots
│
├── logs/
├── benchmarks/
└── tests/
    ├── test_metadata.py
    ├── test_stats.py
    └── test_filters.py