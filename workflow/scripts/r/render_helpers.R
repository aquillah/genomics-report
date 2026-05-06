#!/usr/bin/env Rscript
# Helper functions sourced by R chunks in Quarto report sections.
# Source this file at the top of any R chunk that needs these utilities.

#' Load lineage color palette from lineage_colors.yaml.
#'
#' @param yaml_path Character. Path to lineage_colors.yaml.
#' @return Named character vector mapping lineage names to hex colors.
load_lineage_colors <- function(yaml_path = "config/lineage_colors.yaml") {
  raw <- yaml::yaml.load_file(yaml_path)
  unlist(raw$lineages)
}


#' Apply project dark-theme ggplot2 aesthetics.
#'
#' @param bg Character. Background hex color.
#' @param text Character. Text hex color.
#' @return A ggplot2 theme object.
theme_epi_dark <- function(bg = "#0f1923", text = "#e8eaf0") {
  ggplot2::theme_minimal(base_family = "IBM Plex Sans") +
    ggplot2::theme(
      plot.background  = ggplot2::element_rect(fill = bg, color = NA),
      panel.background = ggplot2::element_rect(fill = bg, color = NA),
      text             = ggplot2::element_text(color = text),
      axis.text        = ggplot2::element_text(color = text),
      panel.grid.major = ggplot2::element_line(color = "#1e2d3d"),
      panel.grid.minor = ggplot2::element_blank(),
      legend.background = ggplot2::element_rect(fill = bg, color = NA),
    )
}
