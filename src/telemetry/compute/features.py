from collections import defaultdict, deque
from statistics import mean, stdev
from telemetry.utils.decorators import logged
from functools import lru_cache


@logged(stage="feature_computation")
def compute_features(events, window_size=20):
    history = defaultdict(lambda: deque(maxlen=window_size))
    for event in events:
        m = event.metrics.copy()
        sid = event.sensor_id

        history[sid].append(m)

        if len(history[sid]) >= 2:
            temps = [x["temperature"] for x in history[sid] if "temperature" in x]
            cpus = [x["cpu_load"] for x in history[sid] if "cpu_load" in x]

            m["temp_mean"] = mean(temps)
            m["temp_std"] = stdev(temps) if len(temps) > 1 else 0
            m["cpu_mean"] = mean(cpus)

        data = dict(event.__dict__)
        data["metrics"] = m
        yield event.__class__(**data)


@lru_cache(maxsize=1024)
def to_geo_cell(lat: float, lon: float) -> str:
    return f"{round(lat,1)}_{round(lon,1)}"
