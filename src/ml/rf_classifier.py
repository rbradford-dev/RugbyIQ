"""
Random Forest style classifier.
Binary: Six Nations (0) vs Southern Hemisphere (1).
Answers SQ1 (feature importances) and SQ2 (regional separability).
"""
import numpy as np
import pandas as pd
import shap
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import LeaveOneOut
from sklearn.metrics import accuracy_score


class StyleClassifier:
    """Classifies team region from style features."""

    def __init__(self):
        self.model = RandomForestClassifier(
            n_estimators=500, random_state=42
        )
        self.explainer = None

    def train_loo_cv(
        self, X: pd.DataFrame, y: pd.Series
    ) -> dict:
        """
        Leave-one-team-out cross-validation.
        N=11 teams is too small for a standard train/test split.
        Returns accuracy, per-team predictions, and report.
        """
        loo   = LeaveOneOut()
        preds = np.zeros(len(X))
        for train_idx, test_idx in loo.split(X):
            self.model.fit(X.iloc[train_idx], y.iloc[train_idx])
            preds[test_idx] = self.model.predict(X.iloc[test_idx])
        # Final fit on all data for SHAP
        self.model.fit(X, y)
        self.explainer = shap.TreeExplainer(self.model)
        return {
            "accuracy": accuracy_score(y, preds),
            "predictions": preds,
        }

    def regional_affinity_scores(self, X: pd.DataFrame) -> pd.Series:
        """
        P(Southern Hemisphere) per team.
        0 = fully Northern style, 1 = fully Southern.
        """
        return pd.Series(
            self.model.predict_proba(X)[:, 1],
            index=X.index,
            name="regional_affinity",
        )

    def feature_importances_df(self) -> pd.DataFrame:
        """Gini importances sorted descending."""
        return pd.DataFrame({
            "feature":   self.model.feature_names_in_,
            "importance": self.model.feature_importances_,
        }).sort_values("importance", ascending=False).reset_index(drop=True)
