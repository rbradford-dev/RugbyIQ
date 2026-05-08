# =============================================================================
# 00_load.R — Load unified dataset into R
# Source this file at the top of every other R script
# =============================================================================
library(tidyverse)

TEAM_VECTORS_PATH  <- "../data/processed/team_vectors.csv"
MATCH_STATS_PATH   <- "../data/processed/match_stats.csv"
REGION_LABELS_PATH <- "../data/processed/region_labels.csv"

load_data <- function() {
  stopifnot(file.exists(TEAM_VECTORS_PATH),  "Run Python feature engineering first")
  stopifnot(file.exists(MATCH_STATS_PATH),   "Run Python feature engineering first")
  list(
    team_vectors  = read_csv(TEAM_VECTORS_PATH,  show_col_types = FALSE),
    match_stats   = read_csv(MATCH_STATS_PATH,   show_col_types = FALSE),
    region_labels = read_csv(REGION_LABELS_PATH, show_col_types = FALSE)
  )
}
