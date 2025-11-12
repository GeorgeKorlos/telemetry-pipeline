import sqlite3
import pandas as pd
from pathlib import Path
from telemetry.store.writer import DB_PATH, PARQUET_PATH


def recent_alerts(limit=100):
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query(
            "SELECT * FROM alerts ORDER BY timestamp DESC LIMIT ?",
            conn,
            params=(limit,),
        )


def top_sensors(n=10):
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query(
            """
            SELECT sensor_id, COUNT(*) as alert_count
            FROM alerts
            GROUP BY sensor_id
            ORDER BY alert_count DESC
            LIMIT ?
            """,
            conn,
            params=(n,),
        )


def load_scores():
    return pd.read_parquet(PARQUET_PATH)
