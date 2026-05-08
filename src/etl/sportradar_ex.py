"""
Sportradar Rugby Union API extractor.
Fetches match timelines and team stats for RWC 2019 and 2023.
Docs: developer.sportradar.com/rugby/reference/rugby-overview
"""
import os
import time
import sqlite3
import requests
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

API_KEY  = os.getenv("SPORTRADAR_API_KEY")
BASE_URL = "https://api.sportradar.com/rugby-union/trial/v3/en"
DB_PATH  = "data/raw/sportradar_cache.db"
RATE_LIMIT_DELAY = 1.0  # seconds between requests (trial = 1 req/sec)


class MatchStats(BaseModel):
    match_id:           str
    team_id:            str
    team_name:          str
    possession_pct:     float | None = None
    territory_pct:      float | None = None
    kicks:              int   | None = None
    carries:            int   | None = None
    rucks_won:          int   | None = None
    rucks_total:        int   | None = None
    meters_gained:      int   | None = None
    tackles_made:       int   | None = None
    tackles_missed:     int   | None = None
    lineouts_won:       int   | None = None
    lineouts_total:     int   | None = None
    scrums_won:         int   | None = None
    scrums_total:       int   | None = None
    points_scored:      int   | None = None


class SportradarExtractor:
    """Fetches and caches Sportradar rugby match data."""

    def __init__(self):
        if not API_KEY:
            raise ValueError("SPORTRADAR_API_KEY not set in .env")
        self.session = requests.Session()
        self.session.headers["x-api-key"] = API_KEY
        self._init_cache()

    # ── Cache ──────────────────────────────────────────────────────
    def _init_cache(self):
        """Create SQLite cache to avoid re-hitting the API."""
        conn = sqlite3.connect(DB_PATH)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS response_cache (
                url TEXT PRIMARY KEY,
                body TEXT,
                fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        conn.close()

    def _get_cached(self, url: str) -> dict | None:
        """Return cached JSON body if it exists, else None."""
        # TODO: implement cache lookup
        return None

    def _cache_response(self, url: str, body: str):
        """Save a response to the SQLite cache."""
        # TODO: implement cache write
        pass

    # ── API calls ──────────────────────────────────────────────────
    def _get(self, endpoint: str) -> dict:
        """Make a rate-limited GET request with cache check."""
        url = f"{BASE_URL}/{endpoint}"
        cached = self._get_cached(url)
        if cached:
            return cached
        time.sleep(RATE_LIMIT_DELAY)
        resp = self.session.get(url)
        resp.raise_for_status()
        self._cache_response(url, resp.text)
        return resp.json()

    def get_season_schedule(self, season_id: str) -> list[dict]:
        """Fetch all matches in a season."""
        # TODO: call /seasons/{season_id}/schedules.json
        pass

    def get_match_timeline(self, match_id: str) -> list[dict]:
        """Fetch key-event timeline for one match (Gold tier)."""
        # TODO: call /sport_events/{match_id}/timeline.json
        pass

    def get_match_stats(self, match_id: str) -> list[MatchStats]:
        """Fetch aggregate team stats for one match."""
        # TODO: call /sport_events/{match_id}/summary.json
        pass

    def fetch_all_rwc(self, tournament_year: int) -> dict:
        """
        Main entry point — fetch all RWC data for a given year.
        Returns {"matches": [...], "stats": [...], "timelines": [...]}
        """
        # TODO: find correct season_id for tournament_year, fetch all
        pass
