import os
from pathlib import Path
import numpy as np
import pandas as pd


DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DATA_PATH = DATA_DIR / "business_events.csv"


def generate_business_events(days: int = 220, seed: int = 42) -> pd.DataFrame:
    """Generate realistic business metrics with seasonality and injected anomalies."""
    rng = np.random.default_rng(seed)
    dates = pd.date_range(end=pd.Timestamp.today().normalize(), periods=days, freq="D")

    rows = []

    for date in dates:
        weekday = date.weekday()
        month = date.month

        # Weekly seasonality
        weekday_signup_factor = 0.75 if weekday >= 5 else 1.0
        weekday_refund_factor = 0.85 if weekday >= 5 else 1.0
        weekday_chargeback_factor = 0.9 if weekday >= 5 else 1.0

        # Q4 seasonal lift
        q4_factor = 1.25 if month in [10, 11, 12] else 1.0

        signups = int(max(0, rng.normal(520 * weekday_signup_factor * q4_factor, 45)))
        refunds = int(max(0, rng.normal(80 * weekday_refund_factor * q4_factor, 12)))
        chargebacks = int(max(0, rng.normal(22 * weekday_chargeback_factor * q4_factor, 5)))

        rows.extend([
            {"event_date": date.date().isoformat(), "metric_name": "signups", "metric_value": signups},
            {"event_date": date.date().isoformat(), "metric_name": "refunds", "metric_value": refunds},
            {"event_date": date.date().isoformat(), "metric_name": "chargebacks", "metric_value": chargebacks},
        ])

    df = pd.DataFrame(rows)

    # Inject controlled anomalies
    anomaly_dates = [
        dates[-35].date().isoformat(),
        dates[-21].date().isoformat(),
        dates[-12].date().isoformat(),
        dates[-5].date().isoformat(),
    ]

    df.loc[(df["event_date"] == anomaly_dates[0]) & (df["metric_name"] == "chargebacks"), "metric_value"] *= 4
    df.loc[(df["event_date"] == anomaly_dates[1]) & (df["metric_name"] == "signups"), "metric_value"] = (
        df.loc[(df["event_date"] == anomaly_dates[1]) & (df["metric_name"] == "signups"), "metric_value"] * 0.35
    ).astype(int)
    df.loc[(df["event_date"] == anomaly_dates[2]) & (df["metric_name"] == "refunds"), "metric_value"] *= 3
    df.loc[(df["event_date"] == anomaly_dates[3]) & (df["metric_name"] == "chargebacks"), "metric_value"] *= 5

    return df


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    df = generate_business_events()
    df.to_csv(DATA_PATH, index=False)
    print(f"Sample data created: {DATA_PATH}")
    print(df.head())


if __name__ == "__main__":
    main()
