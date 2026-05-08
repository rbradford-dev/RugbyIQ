"""
TeamProfile — aggregates all match data for one team.
"""
import numpy as np
import pandas as pd
from src.features.style_vector import StyleVector, STYLE_FEATURES, REGIONS


class TeamProfile:
    """Per-team container for match-level stats across a tournament."""

    def __init__(self, team_name: str, team_key: str):
        self.team_name  = team_name
        self.team_key   = team_key
        self.region     = REGIONS.get(team_key, "Unknown")
        self.matches:   list[dict] = []

    def add_match(self, stats: dict) -> None:
        """Add one match's unified stats dict."""
        self.matches.append(stats)

    def to_style_vector(self, tournament: str) -> StyleVector:
        """Compute aggregated + normalized style vector for this team."""
        if not self.matches:
            raise ValueError(f"No matches for {self.team_name}")
        # TODO: average numeric features across matches
        # TODO: compute derived features (rates, ratios)
        # TODO: return StyleVector with filled features dict
        pass

    def style_consistency(self) -> float:
        """
        Mean pairwise cosine similarity across per-match style vectors.
        High → rigid style.  Low → adaptive style.
        """
        if len(self.matches) < 2:
            return 1.0
        # TODO: build per-match vectors and compute pairwise similarity
        pass

    def per_match_vectors(self, tournament: str) -> list[StyleVector]:
        """One StyleVector per match (for consistency analysis)."""
        # TODO: return list of per-match StyleVectors
        pass
