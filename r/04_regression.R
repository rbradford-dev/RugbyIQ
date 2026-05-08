# =============================================================================
# 04_regression.R — GLM regression: style features → match outcomes
# Poisson: points scored  |  Logistic: P(win)
# Answers SQ3: are style signatures associated with scoring outcomes?
# Outputs: regression_output.csv
# =============================================================================
library(MASS)
library(tidyverse)
source("00_load.R")

run_poisson_glm <- function(match_stats) {
  # Poisson GLM: points scored ~ style features
  # TODO: model <- glm(points_scored ~ possession_pct + kicks_per_carry + ...,
  #                    data = match_stats, family = poisson)
  # TODO: step_model <- stepAIC(model, direction = "both")
  # TODO: summary(step_model)
  NULL
}

run_logistic_glm <- function(match_stats) {
  # Logistic GLM: P(win) ~ style features
  # TODO: model <- glm(won ~ possession_pct + kicks_per_carry + ...,
  #                    data = match_stats, family = binomial)
  # TODO: step_model <- stepAIC(model, direction = "both")
  NULL
}

run_regression <- function() {
  data <- load_data()
  pois_model <- run_poisson_glm(data$match_stats)
  logi_model <- run_logistic_glm(data$match_stats)
  # TODO: extract coefficients, save to regression_output.csv
  message("Regression done")
}

run_regression()
