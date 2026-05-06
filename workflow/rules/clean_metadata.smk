"""Rule: validate and clean raw sequences_metadata.tsv.

Input:  data/raw/sequences_metadata.tsv
Output: data/processed/metadata_clean.tsv
"""


rule clean_metadata:
    input:
        RAW_METADATA,
    output:
        CLEAN_METADATA,
    log:
        "logs/clean_metadata.log",
    benchmark:
        "benchmarks/clean_metadata.tsv"
    conda:
        "../envs/python.yaml"
    script:
        "../scripts/python/clean_metadata.py"
