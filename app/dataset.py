from pathlib import Path
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
DATA_DIR = BASE / "data"
CSV_PATH = DATA_DIR / "synthetic_transactions.csv"


def create_synthetic_dataset(n=5000, seed=42):

    DATA_DIR.mkdir(exist_ok=True)

    if CSV_PATH.exists():
        return CSV_PATH

    rng = np.random.default_rng(seed)

    login_hour = rng.integers(0, 24, n)
    failed = np.clip(rng.poisson(0.8, n), 0, 15)

    new_device = rng.binomial(1, 0.18, n)
    new_location = rng.binomial(1, 0.12, n)

    amount = np.round(
        rng.lognormal(5.5, 1.0, n), 2
    )

    velocity = np.clip(
        rng.poisson(1.2, n), 0, 12
    )

    age = np.clip(
        rng.exponential(700, n).astype(int),
        0, 5000
    )

    logit = (
        -4.0
        + 0.55 * (failed >= 5)
        + 0.9 * new_device
        + 1.0 * new_location
        + 0.55 * (amount >= 10000)
        + 0.65 * (velocity >= 5)
        + 0.7 * (age < 7)
    )

    prob = 1 / (1 + np.exp(-logit))

    label = rng.binomial(1, prob)

    df = pd.DataFrame({
        "login_hour": login_hour,
        "failed_logins_24h": failed,
        "new_device": new_device,
        "new_location": new_location,
        "transaction_amount": amount,
        "transactions_last_hour": velocity,
        "account_age_days": age,
        "is_suspicious": label
    })

    df.to_csv(CSV_PATH, index=False)

    return CSV_PATH
