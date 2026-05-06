"""Rule: filter Auspice JSON to the selected year/month window.

TODO: Replace this rule's input with UCSC USHER-generated Auspice JSON once
      the USHER tree-building step is integrated. For now, tree_latest.json
      is assumed to be pre-provided in data/processed/auspice/.

Input:  data/processed/auspice/tree_latest.json  (pre-built, read-only)
Output: data/processed/auspice/tree_filtered_{year}_{month}.json
"""


rule filter_auspice:
    input:
        AUSPICE_TREE,
    output:
        TREE_OUT,
    params:
        year=YEAR,
        months=MONTHS,
        highlight_color=_cfg["colors"]["new_sequence"],
    log:
        f"logs/filter_auspice_{YEAR}_{MONTHS[-1]:02d}.log",
    benchmark:
        f"benchmarks/filter_auspice_{YEAR}_{MONTHS[-1]:02d}.tsv"
    conda:
        "../envs/python.yaml"
    script:
        "../scripts/python/filter_auspice.py"
