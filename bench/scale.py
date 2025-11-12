import time, csv, argparse, pathlib, random
from src.telemetry.pipeline.main import process_pipeline
from src.telemetry.ingest.models import RawEvent


def make_events(n):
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


def run(n):
    t0 = time.perf_counter()
    c = 0
    for _ in process_pipeline(make_events(n)):
        c += 1
    dt = time.perf_counter() - t0
    return c, dt, c / dt


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="reports/scale.csv")
    args = parser.parse_args()
    pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for n in (10_000, 20_000, 50_000, 100_000):
        count, dt, eps = run(n)
        rows.append({"n": n, "seconds": round(dt, 3), "eps": round(eps, 1)})
        print(rows[-1])
    with open(args.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["n", "seconds", "eps"])
        w.writeheader()
        w.writerows(rows)
