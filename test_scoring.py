from src.telemetry.pipeline.scoring import compute_scores
from src.telemetry.ingest.models import RawEvent


def test_scores_in_range():
    event = RawEvent(
        0,
        "id-1",
        0,
        0,
        {
            "temperature_K": 300,
            "temp_mean": 300,
            "temp_std": 1,
            "cpu_load_frac": 0.5,
            "vibration": 1,
        },
    )
    out = next(compute_scores([event]))
    assert 0 <= out.metrics["health_score"] <= 1
