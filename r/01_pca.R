# =============================================================================
# 01_pca.R — PCA on the team style matrix
# Answers SQ1: which variables most differentiate team styles?
# Outputs: pca_results.csv, pca_scree.pdf, pca_biplot.pdf
# =============================================================================
library(FactoMineR)
library(factoextra)
library(ggplot2)
source("00_load.R")

run_pca <- function() {
  data <- load_data()
  mat  <- data$team_vectors |>
    left_join(data$region_labels, by = "team_name") |>
    column_to_rownames("team_name")

  features <- mat |> select(where(is.numeric))
  pca      <- PCA(features, scale.unit = TRUE, graph = FALSE)

  # Scree plot — how many PCs to keep?
  p_scree <- fviz_eig(pca, addlabels = TRUE)
  ggsave("../outputs/figures/pca_scree.pdf", p_scree, width = 8, height = 5)

  # Biplot colored by region — answers SQ2 visually
  # TODO: fviz_pca_biplot() with region color grouping

  # Variable contribution — answers SQ1
  # TODO: fviz_contrib() for PC1 and PC2

  # Save PC scores per team
  pc_scores <- as.data.frame(pca$ind$coord) |>
    rownames_to_column("team_name")
  write_csv(pc_scores, "../data/processed/pca_results.csv")
  message("PCA done → data/processed/pca_results.csv")
  invisible(pca)
}

run_pca()
