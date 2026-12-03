from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"


@lru_cache(maxsize=1)
def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    matches = pd.read_csv(
        PROCESSED / "matches.csv",
        usecols=[
            "match_id", "season", "venue", "team_1", "team_2", "winner",
            "win_by_runs", "win_by_wickets",
        ],
    )
    deliveries = pd.read_csv(
        PROCESSED / "deliveries.csv",
        usecols=[
            "batter", "bowler", "batter_runs", "total_runs", "legal_ball",
            "credited_wicket", "player_out",
        ],
    )
    return matches, deliveries


def overview() -> dict:
    matches, deliveries = load_data()
    valid = matches.dropna(subset=["winner"])
    won_by_runs = valid["win_by_runs"].fillna(0).gt(0).sum()
    won_by_wickets = valid["win_by_wickets"].fillna(0).gt(0).sum()
    return {
        "matches": len(matches),
        "deliveries": len(deliveries),
        "seasons": int(matches["season"].nunique()),
        "teams": int(pd.unique(matches[["team_1", "team_2"]].values.ravel()).size),
        "players": int(pd.unique(deliveries[["batter", "bowler"]].dropna().values.ravel()).size),
        "venues": int(matches["venue"].nunique()),
        "batting_first_wins": int(won_by_runs),
        "chasing_wins": int(won_by_wickets),
        "tied_or_no_result": int(len(valid) - won_by_runs - won_by_wickets),
    }


def season_counts() -> list[dict]:
    matches, _ = load_data()
    result = matches.groupby("season").size().reset_index(name="matches")
    return [{"season": str(row.season), "matches": int(row.matches)} for row in result.itertuples()]


def team_standings() -> list[dict]:
    matches, _ = load_data()
    teams = pd.unique(matches[["team_1", "team_2"]].values.ravel())
    rows = []
    for team in sorted(team for team in teams if pd.notna(team)):
        played = matches[(matches["team_1"] == team) | (matches["team_2"] == team)]
        won = played["winner"].eq(team).sum()
        rows.append({
            "team": team,
            "played": int(len(played)),
            "won": int(won),
            "win_percentage": round(float(won / len(played) * 100), 1) if len(played) else 0,
        })
    return sorted(rows, key=lambda row: row["win_percentage"], reverse=True)


def top_batters(limit: int = 15) -> list[dict]:
    _, deliveries = load_data()
    batting = deliveries.groupby("batter").agg(
        runs=("batter_runs", "sum"),
        balls=("legal_ball", "sum"),
        fours=("batter_runs", lambda values: int((values == 4).sum())),
        sixes=("batter_runs", lambda values: int((values == 6).sum())),
    ).reset_index()
    dismissed = deliveries.dropna(subset=["player_out"])
    dismissals = dismissed.groupby("player_out").size()
    batting["dismissals"] = batting["batter"].map(dismissals).fillna(0).astype(int)
    batting["average"] = np.where(
        batting["dismissals"] > 0,
        batting["runs"] / batting["dismissals"],
        batting["runs"],
    )
    batting["strike_rate"] = np.where(
        batting["balls"] > 0,
        batting["runs"] / batting["balls"] * 100,
        0,
    )
    batting = batting.sort_values("runs", ascending=False).head(limit)
    return [
        {
            "player": row.batter,
            "runs": int(row.runs),
            "balls": int(row.balls),
            "average": round(float(row.average), 2),
            "strike_rate": round(float(row.strike_rate), 2),
            "fours": int(row.fours),
            "sixes": int(row.sixes),
        }
        for row in batting.itertuples()
    ]


def top_bowlers(limit: int = 15) -> list[dict]:
    _, deliveries = load_data()
    valid = deliveries.copy()
    bowling = valid.groupby("bowler").agg(
        balls=("legal_ball", "sum"),
        runs_conceded=("total_runs", "sum"),
        wickets=("credited_wicket", "sum"),
    ).reset_index()
    bowling["economy"] = np.where(
        bowling["balls"] > 0,
        bowling["runs_conceded"] / bowling["balls"] * 6,
        0,
    )
    bowling["average"] = np.where(
        bowling["wickets"] > 0,
        bowling["runs_conceded"] / bowling["wickets"],
        0,
    )
    bowling = bowling.sort_values("wickets", ascending=False).head(limit)
    return [
        {
            "player": row.bowler,
            "wickets": int(row.wickets),
            "balls": int(row.balls),
            "economy": round(float(row.economy), 2),
            "average": round(float(row.average), 2),
        }
        for row in bowling.itertuples()
    ]


def player_profile(player: str) -> dict:
    _, deliveries = load_data()
    player_balls = deliveries[deliveries["batter"] == player]
    batting_runs = int(player_balls["batter_runs"].sum())
    batting_balls = int(player_balls["legal_ball"].sum())
    dismissals = int(deliveries["player_out"].eq(player).sum())
    bowling = deliveries[deliveries["bowler"] == player]
    bowling_wickets = int(bowling["credited_wicket"].sum())
    bowling_runs = int(bowling["total_runs"].sum())
    bowling_balls = int(bowling["legal_ball"].sum())
    return {
        "player": player,
        "batting_runs": batting_runs,
        "batting_balls": batting_balls,
        "batting_average": round(batting_runs / dismissals, 2) if dismissals else batting_runs,
        "batting_strike_rate": round(batting_runs / batting_balls * 100, 2) if batting_balls else 0,
        "bowling_wickets": bowling_wickets,
        "bowling_economy": round(bowling_runs / bowling_balls * 6, 2) if bowling_balls else 0,
    }


def venue_stats(limit: int = 20) -> list[dict]:
    matches, deliveries = load_data()
    venues = matches.groupby("venue").agg(matches=("match_id", "count"), first_wins=("winner", "count")).reset_index()
    venues = venues.sort_values("matches", ascending=False).head(limit)
    rows = []
    for row in venues.itertuples():
        venue_matches = matches[matches["venue"] == row.venue]
        chasing_wins = int(venue_matches["win_by_wickets"].fillna(0).gt(0).sum())
        first_wins = int(venue_matches["win_by_runs"].fillna(0).gt(0).sum())
        rows.append({
            "venue": row.venue,
            "matches": int(row.matches),
            "batting_first_wins": first_wins,
            "chasing_wins": chasing_wins,
        })
    return rows
