<div align="center">

# IPL InsightX

### Cricket Analytics & Predictive Intelligence Platform

*Explore real IPL history. Understand player and team performance. Experiment with match-outcome predictions.*

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)
[![Render](https://img.shields.io/badge/Deployed%20with-Render-46E3B7?logo=render&logoColor=white)](https://render.com/)

[View Repository](https://github.com/aditiyes/IPL-InsightX) · [Local API Documentation](http://127.0.0.1:8000/docs) · [Report a Bug](https://github.com/aditiyes/IPL-InsightX/issues) · [Request a Feature](https://github.com/aditiyes/IPL-InsightX/issues)

</div>

---

## What is IPL InsightX?

**IPL InsightX** is a full-stack cricket intelligence application that transforms real historical IPL data into useful analytics. It combines data engineering, statistical analysis, machine learning, interactive web visualizations and REST APIs in one deployable product.

> **Historical data and predictions are intentionally separated.** Every statistic is calculated from Cricsheet match records; machine-learning output is clearly presented as an estimate rather than a guaranteed outcome.

---

## Key Highlights

| Dataset | Analytics | Intelligence |
|---|---|---|
| 1,243 match records | Batting averages and strike rates | Match-outcome prediction |
| 295,732 deliveries | Bowling averages and economy | Team win probabilities |
| 19 seasons | Team win percentages | Toss and venue context |
| 806 unique players | Venue performance | REST API access |
| 41 venues | Season-wise insights | Docker-ready deployment |

---

## Features

- **Historical Match Overview** — matches, seasons, teams, players, venues and win patterns
- **Team Intelligence** — matches, victories and winning percentages
- **Batting Analytics** — runs, balls, dismissals, average, strike rate, fours and sixes
- **Bowling Analytics** — wickets, legal balls, economy and bowling average
- **Venue Analysis** — batting-first and chasing outcomes for popular venues
- **Player Profiles** — batting and bowling summaries through dedicated API endpoints
- **What-If Match Predictor** — estimates a winner from teams, venue, toss and season
- **Responsive Dashboard** — polished Bootstrap interface for desktop and mobile
- **Interactive API** — JSON endpoints for applications and further analysis

---

## Technology Stack

| Layer | Technologies |
|---|---|
| Application | Python 3.11+, FastAPI, Jinja2 |
| Data | Pandas, NumPy, SQLite, SQLAlchemy |
| Machine Learning | Scikit-learn, Joblib |
| Frontend | HTML5, CSS3, Bootstrap 5, JavaScript, Bootstrap Icons |
| Visual Analytics | Plotly, Matplotlib, Seaborn |
| Deployment | Docker, Render, GitHub Actions |
| Testing | Pytest, FastAPI TestClient |

---

## Application Architecture

```text
Cricsheet JSON
      |
      v
Data Ingestion Pipeline
      |
      +--> Raw JSON records
      |
      +--> Clean CSV datasets
      |
      +--> SQLite database
                    |
        +-----------+-----------+
        v                       v
  Analytics module       ML training pipeline
        |                       |
        v                       v
  FastAPI REST APIs <--- Joblib model artifact
        |
        v
 Jinja2 dashboard
```

---

## Getting Started

### Prerequisites

- Python 3.11 or newer
- Git
- Docker Desktop *(optional)*

### Local Setup

```powershell
# Clone the repository
git clone https://github.com/aditiyes/IPL-InsightX.git
cd IPL-InsightX

# Create and activate a virtual environment
py -3.11 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1

# Install dependencies
py -m pip install -r requirements.txt

# Process the Cricsheet data
py scripts/ingest_cricsheet.py

# Train the baseline outcome model
py scripts/train_model.py

# Start the application
py -m uvicorn app.main:app --reload
```

Open **http://127.0.0.1:8000**.

Interactive API documentation is available at **http://127.0.0.1:8000/docs**.

---

## Docker

```powershell
docker build -t ipl-insightx .
docker run --rm -p 8000:10000 ipl-insightx
```

The container ingests the raw match files and trains the prediction model automatically during the image build.

---

## API Examples

### Overview

```http
GET /api/overview
```

### Team standings

```http
GET /api/teams
```

### Top batters

```http
GET /api/batters?limit=15
```

### Top bowlers

```http
GET /api/bowlers?limit=15
```

### Player profile

```http
GET /api/players/V Kohli
```

### Match estimate

```http
POST /api/predict
Content-Type: application/json

{
  "team_1": "Mumbai Indians",
  "team_2": "Chennai Super Kings",
  "venue": "Wankhede Stadium",
  "toss_winner": "Mumbai Indians",
  "toss_decision": "bat",
  "season": 2025
}
```

---

## Data Source & Statistical Definitions

Historical IPL matches and ball-by-ball deliveries are sourced from [Cricsheet](https://cricsheet.org/).

- **Batting average** = runs scored / times dismissed
- **Batting strike rate** = runs scored / balls faced × 100
- **Bowling economy** = runs conceded / legal balls × 6
- **Bowling average** = runs conceded / wickets credited to the bowler
- **Bowling strike rate** = legal balls / wickets credited to the bowler

Wide and no-ball treatment follows cricket-statistics conventions, and raw source files remain separate from processed datasets.

---

## Machine Learning

The baseline model uses team names, venue, toss winner, toss decision and season to estimate match outcomes.

The current holdout run is recorded as:

| Metric | Holdout Result |
|---|---:|
| Accuracy | 48.77% |
| ROC-AUC | 54.68% |

These results demonstrate the baseline. Future versions may improve the model using head-to-head records, recent form, player availability and in-match state.

---

## Project Structure

```text
IPL-InsightX/
├── app/
│   ├── analytics.py
│   ├── main.py
│   └── templates/
├── artifacts/
├── data/
│   ├── raw/cricsheet/
│   └── processed/
├── scripts/
│   ├── ingest_cricsheet.py
│   └── train_model.py
├── static/
├── tests/
├── Dockerfile
├── render.yaml
└── requirements.txt
```

---

## Testing

```powershell
py -m pytest -q
```

Tests cover dashboard rendering, dataset-backed overview calculations, leaderboard output and the overview API.

---

## Deploy to Render

The repository includes a [Render Blueprint](./render.yaml).

1. Open [New Blueprint deployment](https://dashboard.render.com/select-repo?type=blueprint).
2. Connect `aditiyes/IPL-InsightX`.
3. Review and apply the configuration.

Render will build the Docker image and expose the FastAPI application publicly.

---

## Roadmap

- [ ] Interactive Plotly match and player charts
- [ ] Pressure Performance Index
- [ ] Player consistency score
- [ ] Player clustering
- [ ] Live in-match win probability
- [ ] PostgreSQL production database
- [ ] Power BI semantic model and dashboard
- [ ] Authentication and saved predictions

---

## Repository

- **GitHub:** https://github.com/aditiyes/IPL-InsightX
- **License:** No license selected yet
- **Data Source:** Cricsheet

---

<div align="center">

Built for learning, analytics and final-year project demonstration.

**IPL InsightX — where cricket data becomes insight.**

</div>
