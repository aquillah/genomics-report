#!/usr/bin/env Rscript
# NOTE: R chunk — ggtree fallback for phylogenetic visualization.
# Used only when Python/Auspice rendering is insufficient.
# TODO: Determine if ggtree output is needed alongside Auspice embed.

#' Render a static phylogenetic tree figure using ggtree.
#'
#' @param tree_path Character. Path to a Newick or Auspice-derived tree file.
#' @param output_path Character. Path for the output PNG/SVG.
#' @param color_by Character. Tip attribute to color by: "lineage" or "location".
#' @return Invisible NULL. Writes plot to output_path.
plot_tree <- function(tree_path, output_path, color_by = "lineage") {
  tree <- ape::read.tree(tree_path)

  p <- ggtree::ggtree(tree) +
    ggtree::geom_tiplab(aes(color = !!rlang::sym(color_by)), size = 2) +
    ggplot2::theme_minimal() +
    ggplot2::labs(title = "Phylogenetic Tree", color = color_by)

  ggplot2::ggsave(output_path, plot = p, width = 10, height = 8, dpi = 300)
  invisible(NULL)
}


# ── Script entry point (when called from Snakemake or CLI) ───────────────────
if (!interactive()) {
  # Snakemake passes input/output via the `snakemake` S4 object
  if (exists("snakemake")) {
    plot_tree(
      tree_path   = snakemake@input[[1]],
      output_path = snakemake@output[[1]],
      color_by    = snakemake@params[["color_by"]]
    )
  } else {
    stop("This script is intended to be run via Snakemake or with explicit arguments.")
  }
}
