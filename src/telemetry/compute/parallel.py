import numpy as np
from concurrent.futures import ProcessPoolExecutor, as_completed


def compute_vectorized(batch):
    for e in batch:
        m = e.metrics
        d = getattr(e, "derived_features", {}) or {}

        power = d.get("power")
        voltage = m.get("voltage")

        if power is not None and voltage is not None:
            efficiency = np.log1p(power) / (voltage + 1e-5)
        else:
            efficiency = None
        d["efficiency"] = efficiency
        e.derived_features = d
    return batch


def parallel_feature_stage(events, batch_size=1000):
    batch = []
    with ProcessPoolExecutor() as pool:
        futures = []
        for event in events:
            batch.append(event)
            if len(batch) >= batch_size:
                futures.append(pool.submit(compute_vectorized, batch))
                batch = []

        for completed_future in as_completed(futures):
            for e in completed_future.result():
                yield e
