import json
import sqlite3
from pathlib import Path
import pandas as pd

DATA_DIR = Path("data")
DB_PATH = DATA_DIR / "alerts.db"
JSONL_PATH = DATA_DIR / "alerts.jsonl"
PARQUET_PATH = DATA_DIR / "score_rows.parquet"


def init_db():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            sensor_id TEXT,
            score REAL,
            type TEXT,
            message TEXT
        );
        CREATE INDEX IF NOT EXISTS idx_alerts_sensor_time
        ON alerts(sensor_id, timestamp);
    """
    )

    conn.commit()
    conn.close()


def write_alert(alert: dict):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(JSONL_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(alert) + "\n")

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO alerts (timestamp, sensor_id, score, type, message)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            alert.get("timestamp"),
            alert.get("sensor_id"),
            alert.get("score"),
            alert.get("type"),
            alert.get("message"),
        ),
    )
    conn.commit()
    conn.close()


def flush_scores(rows: list[dict]):
    if not rows:
        return

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(rows)
    df.to_parquet(
        PARQUET_PATH,
        engine="pyarrow",
        index=False,
        append=True if PARQUET_PATH.exists() else False,
    )
