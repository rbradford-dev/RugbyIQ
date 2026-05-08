"""
Monte Carlo RWC bracket simulator.
Runs 10,000 tournament simulations → P(win championship) per team.
"""
import random
from collections import Counter
from dataclasses import dataclass, field
from src.ml.match_prediction import BradleyTerryModel

# RWC 2023 pool structure (used for simulation)
RWC_2023_POOLS = {
    "A": ["New Zealand", "France",       "Italy",    "Uruguay",  "Namibia"],
    "B": ["South Africa","Ireland",      "Scotland", "Tonga",    "Romania"],
    "C": ["Wales",       "Australia",    "Fiji",     "Georgia",  "Portugal"],
    "D": ["England",     "Japan",        "Argentina","Samoa",    "Chile"],
}

# Points system
WIN = 4; DRAW = 2; LOSS = 0; BONUS_TRY = 1; BONUS_LOSS = 1


@dataclass
class StandingsEntry:
    team:    str
    played:  int = 0
    points:  int = 0   # competition points
    pd:      int = 0   # points differential (tiebreaker)


def simulate_match(team_a: str, team_b: str,
                   model: BradleyTerryModel) -> tuple[str, str]:
    """Return (winner, loser) by sampling from model probability."""
    p = model.predict_proba(team_a, team_b)
    return (team_a, team_b) if random.random() < p else (team_b, team_a)


def simulate_pool_stage(
    pools: dict[str, list[str]], model: BradleyTerryModel
) -> dict[str, list[StandingsEntry]]:
    """
    Each team plays all others in its pool (round-robin).
    Returns standings per pool sorted by competition points.
    """
    standings: dict[str, dict[str, StandingsEntry]] = {}
    for pool, teams in pools.items():
        pool_standings = {t: StandingsEntry(team=t) for t in teams}
        for i in range(len(teams)):
            for j in range(i + 1, len(teams)):
                winner, loser = simulate_match(teams[i], teams[j], model)
                pool_standings[winner].points += WIN
                pool_standings[winner].played += 1
                pool_standings[loser].played  += 1
        standings[pool] = sorted(
            pool_standings.values(),
            key=lambda e: e.points, reverse=True
        )
    return standings


def get_qualifiers(
    standings: dict[str, list[StandingsEntry]]
) -> list[str]:
    """Top 2 from each pool advance to quarterfinals (8 teams total)."""
    qualifiers = []
    for pool_standings in standings.values():
        qualifiers.extend([e.team for e in pool_standings[:2]])
    return qualifiers


def simulate_knockout(teams: list[str],
                      model: BradleyTerryModel) -> str:
    """
    Single-elimination bracket: QF → SF → Final.
    Seeding: 1A v 2B, 1B v 2A, 1C v 2D, 1D v 2C.
    """
    remaining = teams[:]
    while len(remaining) > 1:
        next_round = []
        for i in range(0, len(remaining), 2):
            winner, _ = simulate_match(remaining[i], remaining[i + 1], model)
            next_round.append(winner)
        remaining = next_round
    return remaining[0]


def run_monte_carlo(
    model: BradleyTerryModel,
    n_simulations: int = 10_000,
    pools: dict = None,
) -> dict[str, float]:
    """
    Run full RWC bracket simulation n times.
    Returns {team_name: P(win_championship)} sorted descending.
    """
    if pools is None:
        pools = RWC_2023_POOLS
    champions: Counter = Counter()
    for _ in range(n_simulations):
        pool_standings = simulate_pool_stage(pools, model)
        qualifiers     = get_qualifiers(pool_standings)
        champion       = simulate_knockout(qualifiers, model)
        champions[champion] += 1
    total = sum(champions.values())
    return dict(sorted(
        {t: c / total for t, c in champions.items()}.items(),
        key=lambda x: x[1], reverse=True
    ))
