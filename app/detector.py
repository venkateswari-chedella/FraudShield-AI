from pathlib import Path
import joblib
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from app.dataset import create_synthetic_dataset

BASE = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE / "fraud_model.joblib"

FEATURES = [
    "login_hour",
    "failed_logins_24h",
    "new_device",
    "new_location",
    "transaction_amount",
    "transactions_last_hour",
    "account_age_days"
]


def train_model():

    path = create_synthetic_dataset()

    data = pd.read_csv(path)

    X = data[FEATURES]
    y = data["is_suspicious"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=0.2,
        random_state=42,
        stratify=y
    )

    model = Pipeline([
        ("scale", StandardScaler()),
        ("classifier", RandomForestClassifier(
            n_estimators=160,
            random_state=42,
            class_weight="balanced"
        ))
    ])

    model.fit(X_train, y_train)

    print("Model accuracy:", model.score(X_test, y_test))

    joblib.dump(model, MODEL_PATH)

    return model


def get_model():

    if not MODEL_PATH.exists():
        return train_model()

    return joblib.load(MODEL_PATH)


def predict_risk(payload):

    model = get_model()

    row = pd.DataFrame(
        [[payload[k] for k in FEATURES]],
        columns=FEATURES
    )

    probability = float(
        model.predict_proba(row)[0][1]
    )

    prediction = int(probability >= 0.5)

    if probability >= 0.75:
        level = "High"
    elif probability >= 0.40:
        level = "Medium"
    else:
        level = "Low"

    reasons = []

    if payload["failed_logins_24h"] >= 5:
        reasons.append("Multiple failed login attempts")

    if payload["new_device"]:
        reasons.append("New device detected")

    if payload["new_location"]:
        reasons.append("New location detected")

    if payload["transactions_last_hour"] >= 5:
        reasons.append("Unusual transaction frequency")

    if payload["transaction_amount"] >= 10000:
        reasons.append("High transaction amount")

    if payload["account_age_days"] < 7:
        reasons.append("New account detected")

    if not reasons:
        reasons.append("No prominent suspicious indicators")

    return {
        "prediction": (
            "Suspicious activity"
            if prediction
            else "No strong suspicious signal"
        ),
        "risk_probability": round(probability, 4),
        "risk_level": level,
        "reasons": reasons,
        "recommendation": (
            "Send for human security review."
            if prediction
            else "Continue monitoring."
        ),
        "model_note": "Educational model trained on synthetic data only."
    }
