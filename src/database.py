import sqlite3
from pathlib import Path
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT_DIR / "data" / "business_events.csv"
OUTPUT_DIR = ROOT_DIR / "output"
DB_PATH = OUTPUT_DIR / "business_metrics.db"


def create_database() -> None:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"{DATA_PATH} not found. Run: python src/generate_data.py"
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(DATA_PATH)

    with sqlite3.connect(DB_PATH) as conn:
        df.to_sql("business_events", conn, if_exists="replace", index=False)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_business_events_date_metric
            ON business_events(event_date, metric_name);
        """)

    print(f"SQLite database created: {DB_PATH}")


if __name__ == "__main__":
    create_database()
