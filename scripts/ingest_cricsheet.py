from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw" / "cricsheet"
PROCESSED_DIR = ROOT / "data" / "processed"
DB_PATH = ROOT / "ipl_insightx.db"


def standard_team(name: str) -> str:
    aliases = {
        "Royal Challengers Bangalore": "Royal Challengers Bengaluru",
        "Delhi Daredevils": "Delhi Capitals",
        "Kings XI Punjab": "Punjab Kings",
    }
    return aliases.get(name, name)


def build_tables() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    match_rows: list[dict] = []
    delivery_rows: list[dict] = []

    for path in sorted(RAW_DIR.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue

        info = data.get("info", {})
        dates = info.get("dates", [])
        outcome = info.get("outcome", {})
        teams = [standard_team(team) for team in info.get("teams", [])]
        toss = info.get("toss", {})
        match_id = str(path.stem)

        match_rows.append({
            "match_id": match_id,
            "season": str(info.get("season", "")),
            "date": dates[0] if dates else None,
            "venue": info.get("venue"),
            "city": info.get("city"),
            "team_1": teams[0] if len(teams) > 0 else None,
            "team_2": teams[1] if len(teams) > 1 else None,
            "toss_winner": standard_team(toss["winner"]) if toss.get("winner") else None,
            "toss_decision": toss.get("decision"),
            "winner": standard_team(outcome["winner"]) if outcome.get("winner") else None,
            "result": "tie" if "tie" in outcome else "no_result" if "result" in outcome and outcome["result"] == "no result" else "won",
            "win_by_runs": outcome.get("by", {}).get("runs"),
            "win_by_wickets": outcome.get("by", {}).get("wickets"),
        })

        innings = data.get("innings", [])
        for innings_no, inning in enumerate(innings, start=1):
            batting_team = standard_team(inning.get("team", ""))
            bowling_team = teams[1] if batting_team == teams[0] else teams[0] if len(teams) > 1 else None
            for over in inning.get("overs", []):
                over_number = int(over["over"])
                for ball_index, delivery in enumerate(over.get("deliveries", []), start=1):
                    runs = delivery.get("runs", {})
                    wicket = delivery.get("wickets", [{}])[0] if delivery.get("wickets") else {}
                    extras = runs.get("extras", 0)
                    is_wide = "wides" in delivery.get("extras", {})
                    is_noball = "noballs" in delivery.get("extras", {})
                    extras_types = delivery.get("extras", {})
                    total_extras = sum(extras_types.values()) if extras_types else 0
                    legal_ball = 0 if is_wide or is_noball else 1
                    dismissal = wicket.get("kind")
                    credited_wicket = 1 if dismissal and dismissal not in {"retired hurt", "obstructing the field"} else 0
                    delivery_rows.append({
                        "match_id": match_id,
                        "innings": innings_no,
                        "over": over_number,
                        "ball": ball_index,
                        "batting_team": batting_team,
                        "bowling_team": bowling_team,
                        "batter": delivery.get("batter"),
                        "bowler": delivery.get("bowler"),
                        "non_striker": delivery.get("non_striker"),
                        "batter_runs": runs.get("batter", 0),
                        "extras": total_extras,
                        "total_runs": runs.get("total", 0),
                        "is_wide": int(is_wide),
                        "is_noball": int(is_noball),
                        "legal_ball": legal_ball,
                        "dismissal": dismissal,
                        "credited_wicket": credited_wicket,
                        "player_out": wicket.get("player_out"),
                    })

    matches = pd.DataFrame(match_rows)
    deliveries = pd.DataFrame(delivery_rows)

    matches["date"] = pd.to_datetime(matches["date"], errors="coerce")
    matches = matches.drop_duplicates("match_id")
    deliveries = deliveries.drop_duplicates(
        ["match_id", "innings", "over", "ball", "batter", "bowler"]
    )

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    matches.to_csv(PROCESSED_DIR / "matches.csv", index=False)
    deliveries.to_csv(PROCESSED_DIR / "deliveries.csv", index=False)

    quality = {
        "raw_match_files": len(list(RAW_DIR.glob("*.json"))),
        "match_records": len(matches),
        "delivery_records": len(deliveries),
        "missing_dates": int(matches["date"].isna().sum()),
        "missing_venues": int(matches["venue"].isna().sum()),
        "missing_winners": int(matches["winner"].isna().sum()),
        "duplicate_match_ids": int(matches["match_id"].duplicated().sum()),
        "seasons": int(matches["season"].nunique()),
        "teams": int(pd.unique(matches[["team_1", "team_2"]].values.ravel()).size),
        "players": int(pd.unique(deliveries[["batter", "bowler"]].values.ravel()).size),
        "venues": int(matches["venue"].nunique()),
    }
    return matches, deliveries, quality


def main() -> None:
    matches, deliveries, quality = build_tables()
    engine = create_engine(f"sqlite:///{DB_PATH}")
    matches.to_sql("matches", engine, if_exists="replace", index=False)
    deliveries.to_sql("deliveries", engine, if_exists="replace", index=False)

    pd.DataFrame([quality]).to_csv(PROCESSED_DIR / "data_quality.csv", index=False)
    print(json.dumps(quality, indent=2))


if __name__ == "__main__":
    main()
