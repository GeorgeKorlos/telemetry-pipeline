import click
import sqlite3
import pandas as pd
import pathlib
import time
from datetime import datetime, timedelta
from telemetry.config.settings import Settings
from telemetry.store import reader, writer
from telemetry.pipeline.main import process_pipeline
from telemetry.ingest.models import RawEvent

settings = Settings()


@click.group()
def cli():
    """Telemetry command-line interface."""
    pass


@cli.command()
def initdb():
    """Initialize SQLite database schema."""
    writer.init_db()
    click.echo("Database initialized.")


@cli.command()
@click.option("--since", default="24h", help="Window, e.g. 24h or 7d")
def report(since):
    """Summarize alerts and scores into reports/summary.md"""
    reports_dir = pathlib.Path("reports")
    reports_dir.mkdir(parents=True, exist_ok=True)

    mult = 3600 if since.endswith("h") else 86400
    qty = int(since[:-1])
    cutoff = datetime.utcnow() - timedelta(seconds=qty * mult)

    conn = sqlite3.connect(writer.DB_PATH)
    alerts = pd.read_sql_query(
        "SELECT * FROM alerts WHERE timestamp >= ?",
        conn,
        params=[cutoff.isoformat()],
    )
    conn.close()

    if alerts.empty:
        click.echo("No alerts found.")
        return

    alerts_per_sensor = alerts.groupby("sensor_id").size().sort_values(ascending=False)
    mean_score = alerts["score"].mean()
    top = alerts.sort_values("score", ascending=False).head(10)

    summary = [
        f"# Summary report (since {since})",
        f"- Total alerts: {len(alerts)}",
        f"- Mean score: {mean_score:.3f}",
        "## Alerts per sensor",
        alerts_per_sensor.to_markdown(),
        "## Top sensors by score",
        top[["sensor_id", "score", "type", "message"]].to_markdown(index=False),
    ]

    out_path = reports_dir / "summary.md"
    out_path.write_text("\n\n".join(summary))
    click.echo(f"Report written to {out_path}")


@cli.command()
def bench():
    """Replay a dummy pipeline and record throughput."""
    reports_dir = pathlib.Path("reports")
    reports_dir.mkdir(parents=True, exist_ok=True)

    n = 100_000

    def generate_events():
        import random

        for i in range(n):
            yield RawEvent(
                timestamp=i,
                sensor_id=f"id-{random.randint(1,100)}",
                lat=0.0,
                lon=0.0,
                metrics={
                    "temperature": 300.0,
                    "voltage": 12.0,
                    "current": 5.0,
                    "vibration": 1.0,
                    "cpu_load": 50.0,
                },
            )

    start = time.perf_counter()
    count = 0
    for _ in process_pipeline(generate_events()):
        count += 1
    elapsed = time.perf_counter() - start
    eps = count / elapsed

    bench_file = reports_dir / "benchmark.csv"
    if not bench_file.exists():
        bench_file.write_text("timestamp,count,seconds,eps\n")
    bench_file.open("a").write(
        f"{datetime.utcnow().isoformat()},{count},{elapsed:.3f},{eps:.1f}\n"
    )

    click.echo(f"Benchmark complete: {count} events in {elapsed:.2f}s → {eps:.1f} EPS")


if __name__ == "__main__":
    cli()
