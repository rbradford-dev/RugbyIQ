"""
Strategy optimizer — prescriptive analytics.
Uses SHAP values to tell each team which style changes maximize
their P(win championship).
"""
import numpy as np
import pandas as pd
from dataclasses import dataclass


@dataclass
class StyleRecommendation:
    feature:                str
    current_value:          float
    target_value:           float
    delta:                  float          # target - current
    predicted_win_prob_gain: float         # estimated P(win) improvement


class StrategyOptimizer:
    """
    Computes gap-weighted style improvement recommendations.
    Algorithm:
      1. Define optimal_style = style vector of RWC champions (centroid)
      2. For each feature k:
           gap_k     = optimal_k - team_k
           priority  = |mean_shap_k| × gap_k
      3. Rank by priority descending → top-N recommendations
    """

    def __init__(self, feature_names: list[str], shap_importances: np.ndarray):
        self.feature_names    = feature_names
        self.shap_importances = shap_importances  # mean |SHAP| per feature
        self.optimal_style:   np.ndarray | None = None

    def set_optimal_style(self, champion_vectors: np.ndarray) -> None:
        """Define optimal as the centroid of RWC-winning team style vectors."""
        self.optimal_style = champion_vectors.mean(axis=0)

    def recommend(
        self, team_name: str, team_vector: np.ndarray, top_n: int = 4
    ) -> list[StyleRecommendation]:
        """Return top_n prioritized style improvements for a team."""
        if self.optimal_style is None:
            raise RuntimeError("Call set_optimal_style() first")
        recs = []
        for i, feat in enumerate(self.feature_names):
            gap      = self.optimal_style[i] - team_vector[i]
            priority = abs(self.shap_importances[i]) * gap
            if abs(gap) > 0.01:  # skip negligible gaps
                recs.append(StyleRecommendation(
                    feature=feat,
                    current_value=float(team_vector[i]),
                    target_value=float(self.optimal_style[i]),
                    delta=float(gap),
                    predicted_win_prob_gain=float(priority),
                ))
        recs.sort(key=lambda r: abs(r.predicted_win_prob_gain), reverse=True)
        return recs[:top_n]

    def format_report(
        self, team_name: str, current_p_win: float,
        recs: list[StyleRecommendation]
    ) -> str:
        """Format a readable strategy report for one team."""
        total_gain = sum(r.predicted_win_prob_gain for r in recs)
        lines = [
            f"{team_name}",
            f"Current P(win RWC): {current_p_win:.1%}  →  "
            f"Projected: {current_p_win + total_gain:.1%}",
            "",
        ]
        for i, r in enumerate(recs, 1):
            arrow = "↑" if r.delta > 0 else "↓"
            lines.append(
                f"  {i}. {arrow} {r.feature:<28} "
                f"{r.current_value:.2f} → {r.target_value:.2f}  "
                f"(+{r.predicted_win_prob_gain:.1%} P(win))"
            )
        return "\n".join(lines)
