"""
Data Sports Group Rugby API extractor.
Secondary source — fills gaps in Sportradar data.
Covers RWC with commentary events and match stats.
"""
import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY  = os.getenv("DSG_API_KEY")
BASE_URL = os.getenv("DSG_BASE_URL", "https://api.datasportsgroup.com/v1")


class DSGExtractor:
    """Extracts match data from the Data Sports Group Rugby API."""

    def __init__(self):
        if not API_KEY:
            raise ValueError("DSG_API_KEY not set in .env")
        self.session = requests.Session()
        self.session.headers["Authorization"] = f"Bearer {API_KEY}"

    def get_competitions(self) -> list[dict]:
        """List available competitions to find RWC IDs."""
        # TODO: GET /competitions
        pass

    def get_matches(self, competition_id: str, season: str) -> list[dict]:
        """Fetch all matches for a competition and season."""
        # TODO: implement
        pass

    def get_match_stats(self, match_id: str) -> dict:
        """Fetch team stats for one match."""
        # TODO: implement
        pass

    def get_commentary(self, match_id: str) -> list[dict]:
        """Fetch in-match commentary events (tries, penalties, etc.)."""
        # TODO: implement — this is the sequential data DSG may provide
        pass
