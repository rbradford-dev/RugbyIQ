# =============================================================================
# 03_tests.R — Hypothesis testing: Six Nations vs Southern Hemisphere
# Mann-Whitney U (per variable) + permutation test (regional distance)
# + Benjamini-Hochberg multiple testing correction
# Answers SQ2 formally
# Outputs: test_results.csv
# =============================================================================
library(vegan)
library(tidyverse)
source("00_load.R")

run_tests <- function() {
  data  <- load_data()
  df    <- data$team_vectors |> left_join(data$region_labels, by = "team_name")
  feats <- df |> select(where(is.numeric)) |> names()

  # Per-variable Mann-Whitney U
  mw_results <- map_dfr(feats, function(feat) {
    sn  <- df |> filter(region == "Six Nations")        |> pull(!!sym(feat))
    sh  <- df |> filter(region == "Southern Hemisphere") |> pull(!!sym(feat))
    wt  <- wilcox.test(sn, sh, exact = FALSE)
    tibble(feature = feat, statistic = wt$statistic, p_value = wt$p.value)
  }) |>
    mutate(p_adjusted = p.adjust(p_value, method = "BH"),
           significant = p_adjusted < 0.05) |>
    arrange(p_adjusted)

  # Permutation test on regional centroid distance (vegan::adonis2)
  # TODO: adonis2(features ~ region, data = df, permutations = 9999)

  write_csv(mw_results, "../data/processed/test_results.csv")
  message("Tests done → data/processed/test_results.csv")
  print(mw_results |> filter(significant))
  invisible(mw_results)
}

run_tests()
