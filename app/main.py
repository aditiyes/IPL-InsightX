from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from .analytics import overview, season_counts, team_standings, top_batters, top_bowlers, player_profile, venue_stats

ROOT = Path(__file__).resolve().parents[1]
app = FastAPI(
    title="IPL InsightX",
    description="Historical IPL analytics and match-outcome prediction",
    version="1.0.0",
)
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")
templates = Jinja2Templates(directory=ROOT / "app" / "templates")


class PredictionRequest(BaseModel):
    team_1: str = Field(..., min_length=2)
    team_2: str = Field(..., min_length=2)
    venue: str = Field(..., min_length=2)
    toss_winner: str
    toss_decision: str = Field(..., pattern="^(bat|field)$")
    season: int = Field(default=2025, ge=2008, le=2100)


@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request):
    return templates.TemplateResponse(
        request,
        "dashboard.html",
        {
            "summary": overview(),
            "seasons": season_counts(),
            "teams": team_standings(),
            "batters": top_batters(10),
            "bowlers": top_bowlers(10),
            "venues": venue_stats(10),
        },
    )


@app.get("/api/overview")
def api_overview():
    return overview()


@app.get("/api/teams")
def api_teams():
    return team_standings()


@app.get("/api/batters")
def api_batters(limit: int = 15):
    return top_batters(min(max(limit, 1), 100))


@app.get("/api/bowlers")
def api_bowlers(limit: int = 15):
    return top_bowlers(min(max(limit, 1), 100))


@app.get("/api/players/{player}")
def api_player(player: str):
    profile = player_profile(player)
    if profile["batting_runs"] == 0 and profile["bowling_wickets"] == 0:
        raise HTTPException(status_code=404, detail="Player not found")
    return profile


@app.post("/api/predict")
def predict_match(payload: PredictionRequest):
    model_path = ROOT / "artifacts" / "match_model.joblib"
    if not model_path.exists():
        raise HTTPException(status_code=503, detail="Model has not been trained")

    model = joblib.load(model_path)
    team_a = min(payload.team_1, payload.team_2)
    team_b = max(payload.team_1, payload.team_2)
    frame = pd.DataFrame([{
        "team_a": team_a,
        "team_b": team_b,
        "venue": payload.venue,
        "toss_winner": payload.toss_winner,
        "toss_decision": payload.toss_decision,
        "season_number": payload.season,
    }])
    team_a_probability = float(model.predict_proba(frame)[0][1])
    team_1_probability = team_a_probability if payload.team_1 == team_a else 1 - team_a_probability

    team_1_probability = round(team_1_probability, 4)
    return {
        "predicted_winner": payload.team_1 if team_1_probability >= 0.5 else payload.team_2,
        "team_1_probability": team_1_probability,
        "team_2_probability": round(1 - team_1_probability, 4),
        "disclaimer": "Historical model estimate, not a guaranteed outcome.",
    }
