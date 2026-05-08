"""
Expected Possession Value (EPV) model — XGBoost.
Rugby equivalent of NFL Expected Points Added.
Trains to predict points_differential from match-level style features.
"""
import numpy as np
import pandas as pd
import xgboost as xgb
import shap
from sklearn.metrics import mean_absolute_error, r2_score

FEATURES = [
    "possession_pct", "territory_pct", "kicks_per_carry",
    "ruck_success_rate", "lineout_success_rate", "meters_per_carry",
    "tackle_success_rate", "opposition_ranking",
]
TARGET = "points_differential"


class EPVModel:
    """XGBoost match outcome model with SHAP interpretability."""

    def __init__(self):
        self.model = xgb.XGBRegressor(
            n_estimators=300, max_depth=4, learning_rate=0.05,
            subsample=0.8, colsample_bytree=0.8,
            reg_alpha=0.1, reg_lambda=1.0, random_state=42,
        )
        self.explainer:  shap.TreeExplainer | None = None
        self.is_trained: bool = False

    def train(self, X: pd.DataFrame, y: pd.Series) -> None:
        """Fit model. Initializes SHAP explainer after training."""
        self.model.fit(X[FEATURES], y)
        self.explainer = shap.TreeExplainer(self.model)
        self.is_trained = True

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        return self.model.predict(X[FEATURES])

    def get_shap_values(self, X: pd.DataFrame) -> np.ndarray:
        """SHAP values — (n_samples × n_features). Positive = increases EPV."""
        if not self.explainer:
            raise RuntimeError("Train model before computing SHAP values")
        return self.explainer.shap_values(X[FEATURES])

    def feature_importance_df(self) -> pd.DataFrame:
        """Return mean |SHAP| per feature, sorted descending."""
        # TODO: compute mean absolute SHAP values and return as DataFrame
        pass

    def validate_time_split(
        self, train_df: pd.DataFrame, test_df: pd.DataFrame
    ) -> dict:
        """
        Train on RWC 2019, test on RWC 2023.
        This is the key validity check: if style predicts 2023 from 2019, it's real.
        """
        self.train(train_df, train_df[TARGET])
        preds = self.predict(test_df)
        return {
            "mae":  mean_absolute_error(test_df[TARGET], preds),
            "r2":   r2_score(test_df[TARGET], preds),
            "n_test": len(test_df),
        }
