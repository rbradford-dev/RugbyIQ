"""
StyleVector — normalized team style representation.
Each team is a point in d-dimensional feature space.
"""
import numpy as np
import pandas as pd
from dataclasses import dataclass, field
from sklearn.preprocessing import StandardScaler

# Ordered list of features in the style vector
STYLE_FEATURES = [
    "possession_pct",       # % of match in possession
    "territory_pct",        # % of match in opponent's half
    "kicks_per_carry",      # kicking vs ball-in-hand ratio
    "kick_from_hand_rate",  # kicks / total possessions
    "ruck_success_rate",    # rucks won / total rucks
    "lineout_success_rate", # lineouts won / total lineouts
    "scrum_success_rate",   # scrums won / total scrums
    "meters_per_carry",     # attacking efficiency
    "tackle_success_rate",  # defensive solidity
    "points_per_possession",# scoring efficiency
]

REGIONS = {
    "ireland":       "Six Nations",
    "scotland":      "Six Nations",
    "england":       "Six Nations",
    "wales":         "Six Nations",
    "france":        "Six Nations",
    "italy":         "Six Nations",
    "new_zealand":   "Southern Hemisphere",
    "south_africa":  "Southern Hemisphere",
    "australia":     "Southern Hemisphere",
    "argentina":     "Southern Hemisphere",
    "fiji":          "Southern Hemisphere",
}


@dataclass
class StyleVector:
    """Normalized style representation for one team in one tournament."""
    team_name:  str
    team_key:   str          # canonical name, lowercase, underscored
    tournament: str          # "RWC_2019" | "RWC_2023"
    region:     str          # "Six Nations" | "Southern Hemisphere"
    n_matches:  int = 0
    features:   dict = field(default_factory=dict)

    def to_array(self) -> np.ndarray:
        """Return features as a numpy array in STYLE_FEATURES order."""
        return np.array([self.features.get(f, np.nan) for f in STYLE_FEATURES])

    def euclidean_distance(self, other: "StyleVector") -> float:
        return float(np.linalg.norm(self.to_array() - other.to_array()))

    def cosine_similarity(self, other: "StyleVector") -> float:
        a, b = self.to_array(), other.to_array()
        norm = np.linalg.norm(a) * np.linalg.norm(b)
        return float(np.dot(a, b) / norm) if norm > 0 else 0.0

    def frobenius_distance(self, other: "StyleVector") -> float:
        """Alias for euclidean on flat vectors (same math)."""
        return self.euclidean_distance(other)


def build_style_matrix(match_stats: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate per-match stats into per-team style vectors.
    Input:  match_stats with columns: team_name, tournament, + STYLE_FEATURES
    Output: (n_teams × n_features) DataFrame indexed by team_name
    """
    # TODO: groupby team_name + tournament, aggregate with mean
    # TODO: compute derived features (kicks_per_carry, rates, etc.)
    pass


def normalize_style_matrix(matrix: pd.DataFrame) -> pd.DataFrame:
    """Z-score normalize each feature column across all teams."""
    scaler = StandardScaler()
    numeric_cols = [c for c in STYLE_FEATURES if c in matrix.columns]
    # TODO: fit_transform and return normalized DataFrame
    pass


def cosine_similarity_matrix(vectors: list[StyleVector]) -> np.ndarray:
    """Return (n × n) pairwise cosine similarity matrix."""
    n = len(vectors)
    mat = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            mat[i, j] = vectors[i].cosine_similarity(vectors[j])
    return mat
