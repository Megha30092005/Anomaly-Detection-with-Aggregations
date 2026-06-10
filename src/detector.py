import sqlite3
from pathlib import Path
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parents[1]
DB_PATH = ROOT_DIR / "output" / "business_metrics.db"
SQL_PATH = ROOT_DIR / "sql" / "anomaly_detection.sql"


def load_all_scores() -> pd.DataFrame:
    """Run SQL anomaly scoring query and return all scored records."""
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"{DB_PATH} not found. Run: python src/database.py"
        )

    query = SQL_PATH.read_text(encoding="utf-8")

    with sqlite3.connect(DB_PATH) as conn:
        df = pd.read_sql_query(query, conn)

    return df


def detect_anomalies(
    z_threshold: float = 2.5,
    min_pct_change: float = 25.0,
    max_alerts_per_day: int = 10,
) -> pd.DataFrame:
    """Filter scored records into business-relevant anomalies."""
    df = load_all_scores()

    anomalies = df[
        (df["z_score"].abs() >= z_threshold)
        & (df["pct_change"].abs() >= min_pct_change)
    ].copy()

    anomalies["direction"] = anomalies["z_score"].apply(
        lambda value: "spike" if value > 0 else "drop"
    )

    anomalies = anomalies.sort_values(
        ["event_date", "severity_score"], ascending=[False, False]
    )

    # Avoid alert fatigue: keep only top N anomalies per day
    anomalies = anomalies.groupby("event_date").head(max_alerts_per_day)

    return anomalies.reset_index(drop=True)


def load_raw_metrics() -> pd.DataFrame:
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"{DB_PATH} not found. Run: python src/database.py"
        )

    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query(
            """
            SELECT event_date, metric_name, SUM(metric_value) AS metric_value
            FROM business_events
            GROUP BY event_date, metric_name
            ORDER BY event_date
            """,
            conn,
        )
