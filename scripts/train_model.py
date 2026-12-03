from __future__ import annotations

from pathlib import Path
import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import accuracy_score, roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"


def main() -> None:
    matches = pd.read_csv(PROCESSED / "matches.csv")
    matches = matches.dropna(subset=["team_1", "team_2", "winner", "venue", "toss_winner", "toss_decision"])
    matches = matches[matches["result"] == "won"].copy()

    matches["team_a"] = matches[["team_1", "team_2"]].min(axis=1)
    matches["team_b"] = matches[["team_1", "team_2"]].max(axis=1)
    matches["target"] = (matches["winner"] == matches["team_a"]).astype(int)
    matches["season_number"] = pd.to_numeric(matches["season"], errors="coerce").fillna(0)

    features = ["team_a", "team_b", "venue", "toss_winner", "toss_decision", "season_number"]
    X = matches[features]
    y = matches["target"]

    categorical = ["team_a", "team_b", "venue", "toss_winner", "toss_decision"]
    numeric = ["season_number"]
    preprocessor = ColumnTransformer([
        ("category", OneHotEncoder(handle_unknown="ignore", sparse_output=False), categorical),
        ("number", "passthrough", numeric),
    ])
    model = Pipeline([
        ("preprocess", preprocessor),
        ("classifier", HistGradientBoostingClassifier(max_iter=150, random_state=42)),
    ])

    split = int(len(matches) * 0.8)
    model.fit(X.iloc[:split], y.iloc[:split])
    predictions = model.predict(X.iloc[split:])
    probabilities = model.predict_proba(X.iloc[split:])[:, 1]

    artifacts = ROOT / "artifacts"
    artifacts.mkdir(exist_ok=True)
    joblib.dump(model, artifacts / "match_model.joblib")
    joblib.dump(features, artifacts / "model_features.joblib")

    print({
        "training_matches": split,
        "test_matches": len(matches) - split,
        "accuracy": round(float(accuracy_score(y.iloc[split:], predictions)), 4),
        "roc_auc": round(float(roc_auc_score(y.iloc[split:], probabilities)), 4),
    })


if __name__ == "__main__":
    main()
