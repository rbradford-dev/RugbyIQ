# =============================================================================
# 02_clustering.R — Hierarchical clustering of team style vectors
# Answers SQ2: do regional clusters emerge?
# Outputs: cluster_assignments.csv, dendrogram.pdf
# =============================================================================
library(cluster)
library(ggdendro)
library(ggplot2)
source("00_load.R")

run_clustering <- function(k = 2, method = "ward.D2") {
  data     <- load_data()
  mat      <- data$team_vectors |> column_to_rownames("team_name") |>
              select(where(is.numeric)) |> scale()
  dist_mat <- dist(mat, method = "euclidean")
  hc       <- hclust(dist_mat, method = method)

  # Silhouette width — validate k=2 (the regional hypothesis)
  sil <- silhouette(cutree(hc, k = k), dist_mat)
  message(sprintf("Mean silhouette width (k=%d): %.3f", k, mean(sil[, 3])))

  # Dendrogram with region-colored leaves
  # TODO: ggdendro::ggdendrogram() + color by region_labels

  # Save cluster assignments
  clusters <- cutree(hc, k = k)
  result   <- tibble(team_name = names(clusters), cluster = clusters)
  write_csv(result, "../data/processed/cluster_assignments.csv")
  message("Clustering done → data/processed/cluster_assignments.csv")
  invisible(list(hclust = hc, silhouette = sil))
}

run_clustering()
