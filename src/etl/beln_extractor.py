"""
BelNaruto / RapidAPI rugby extractor.
Tertiary source — result verification and coverage gap-filling only.
"""
import os
import requests
from dotenv import load_dotenv

load_dotenv()

RAPIDAPI_KEY  = os.getenv("RAPIDAPI_KEY")
RAPIDAPI_HOST = os.getenv("RAPIDAPI_HOST", "rugby-api.p.rapidapi.com")
HEADERS = {
    "X-RapidAPI-Key":  RAPIDAPI_KEY,
    "X-RapidAPI-Host": RAPIDAPI_HOST,
}
BASE_URL = f"https://{RAPIDAPI_HOST}"


class BelNarutoExtractor:
    """Extracts basic match results from BelNaruto RapidAPI."""

    def get_leagues(self) -> list[dict]:
        """List all available leagues/competitions."""
        # TODO: GET /leagues
        pass

    def get_match_result(self, match_id: str) -> dict:
        """Fetch score and result for one match."""
        # TODO: implement
        pass

    def get_team_stats(self, team_id: str, season: str) -> dict:
        """Fetch basic season statistics for a team."""
        # TODO: implement
        pass
