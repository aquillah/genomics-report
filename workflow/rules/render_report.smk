"""Rule: render the Quarto report for the selected year/month.

Produces a self-contained HTML report.
TODO: Add PDF output via WeasyPrint once that step is ready.

Input:  data/processed/metadata_clean.tsv + filtered Auspice JSON
Output: results/reports/report_{year}_{month:02d}.html
"""


rule render_report:
    input:
        metadata=CLEAN_METADATA,
        tree=TREE_OUT,
        qmd="report/index.qmd",
    output:
        REPORT_OUT,
    params:
        year=YEAR,
        month=MONTHS[-1],
    log:
        f"logs/render_report_{YEAR}_{MONTHS[-1]:02d}.log",
    benchmark:
        f"benchmarks/render_report_{YEAR}_{MONTHS[-1]:02d}.tsv"
    conda:
        "../envs/python.yaml"
    shell:
        """
        quarto render {input.qmd} \
            -P default_year:{params.year} \
            -P default_month:{params.month} \
            --output-dir $(dirname {output}) \
            > {log} 2>&1
        """
    # TODO: PDF variant (WeasyPrint)
    # shell:
    #     "quarto render {input.qmd} --to pdf --output-dir $(dirname {output}) >> {log} 2>&1"
