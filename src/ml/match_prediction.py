"""
Match prediction model — Bradley-Terry extended with style covariates.
P(A beats B) = σ(β_A − β_B + γ · (style_A − style_B))
Foundation for the tournament simulator (monte_carlo.py).
"""
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit  # sigmoid


class BradleyTerryModel:
    """
    Extended Bradley-Terry paired comparison model.
    Estimates team strength parameters (β) and style coefficients (γ)
    via maximum likelihood estimation.
    """

    def __init__(self):
        self.team_strengths: dict[str, float] = {}
        self.style_weight:   float = 0.0
        self.teams:          list[str] = []

    def _log_likelihood(self, params: np.ndarray, matches: pd.DataFrame) -> float:
        """Negative log-likelihood for MLE (minimized by scipy)."""
        # params = [β_0, β_1, ..., β_n-1, γ]
        # TODO: implement Bradley-Terry log-likelihood
        return 0.0

    def fit(self, matches: pd.DataFrame) -> None:
        """
        Estimate β and γ via MLE.
        matches: DataFrame with [team_a, team_b, style_diff, result (1=a wins)]
        """
        self.teams = list(set(matches["team_a"]) | set(matches["team_b"]))
        n = len(self.teams)
        # Initial params: all zeros (equal strength, no style effect)
        x0 = np.zeros(n + 1)
        result = minimize(
            self._log_likelihood, x0,
            args=(matches,), method="L-BFGS-B"
        )
        for i, team in enumerate(self.teams):
            self.team_strengths[team] = result.x[i]
        self.style_weight = result.x[-1]

    def predict_proba(self, team_a: str, team_b: str,
                      style_diff: float = 0.0) -> float:
        """Return P(team_a beats team_b)."""
        beta_a = self.team_strengths.get(team_a, 0.0)
        beta_b = self.team_strengths.get(team_b, 0.0)
        return float(expit(beta_a - beta_b + self.style_weight * style_diff))

    def validate(self, train: pd.DataFrame, test: pd.DataFrame) -> dict:
        """Train on 2019, evaluate on 2023. Baseline = always pick higher-ranked."""
        self.fit(train)
        preds = [
            self.predict_proba(row.team_a, row.team_b, row.style_diff) > 0.5
            for _, row in test.iterrows()
        ]
        actual = test["result"].tolist()
        accuracy = sum(p == a for p, a in zip(preds, actual)) / len(actual)
        baseline = sum(actual) / len(actual)  # always predict team_a wins
        return {"accuracy": accuracy, "baseline": baseline, "n_test": len(test)}
