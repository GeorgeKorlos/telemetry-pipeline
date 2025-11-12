from telemetry.utils.decorators import logged
import math


def sigmoid(x: float) -> float:
    return 1 / (1 + math.exp(-x))


@logged(stage="scoring")
def compute_scores(events):
    for e in events:
        m = e.metrics.copy()

        temp = m.get("temperature", 0.0)
        temp_mean = m.get("temp_mean", 0.0)
        temp_std = m.get("temp_std", 1.0)
        cpu = m.get("cpu_load", 0.7)
        vib = m.get("vibration", 1.0)

        m["temp_z"] = (temp - temp_mean) / (temp_std + 1e-6)

        m["health_score"] = sigmoid(
            -0.01 * abs(m["temp_z"]) - 0.05 * (cpu - 0.7) - 0.02 * (vib - 1.0)
        )

        data = dict(e.__dict__)
        data["metrics"] = m
        yield e.__class__(**data)
