# IPL InsightX

IPL InsightX is a professional cricket analytics and predictive intelligence application built with FastAPI, SQLite, Pandas, Scikit-learn and Plotly.

## Run locally

```powershell
py -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
py -m pip install -r requirements.txt
py scripts/ingest_cricsheet.py
py scripts/train_model.py
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000`.

## Deploy to Render

1. Open the [Render Blueprint deployment page](https://dashboard.render.com/select-repo?type=blueprint).
2. Connect the GitHub repository `aditiyes/IPL-InsightX`.
3. Apply the `render.yaml` configuration.

The Docker image ingests Cricsheet data and trains the baseline model during its build.

## Data

Raw historical match files are sourced from **Cricsheet IPL JSON** (`https://cricsheet.org/`). Cricsheet data is under the Creative Commons Attribution 4.0 license. The project does not fabricate match or player records. Raw and processed data are kept separate.

## Core technology

- FastAPI and Jinja2 for the application
- SQLite and SQLAlchemy for local analytics storage
- Pandas and NumPy for cleaning and metrics
- Scikit-learn for match-outcome modelling
- Plotly for interactive charts
- Docker and GitHub Actions for deployment automation
