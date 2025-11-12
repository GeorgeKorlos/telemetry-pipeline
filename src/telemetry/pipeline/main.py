from telemetry.pipeline.stages import (
    enrich_geo,
    validate_ranges,
    normalize_units,
    feature_extraction,
)
from telemetry.compute.features import compute_features, to_geo_cell
from telemetry.compute.parallel import compute_vectorized, parallel_feature_stage
from telemetry.compute.scoring import compute_scores
from telemetry.pipeline.alerts import generate_alerts
from telemetry.utils.contexts import ProfilerContext
from telemetry.pipeline.schema import FeatureRow
from telemetry.ingest.models import RawEvent
from telemetry.utils.logging_utils import get_logger
from typing import Iterable, Iterator
import random

log = get_logger(__name__)


def process_pipeline(raw_events: Iterable[RawEvent]) -> Iterator[FeatureRow]:
    for row in generate_alerts(
        compute_scores(
            parallel_feature_stage(
                compute_features(
                    enrich_geo(normalize_units(validate_ranges(raw_events)))
                )
            )
        )
    ):
        yield row


def demo_pipeline(n_events: int = 100_000):
    log.info("demo_start", total=n_events)
    events = (
        RawEvent(
            timestamp=i,
            sensor_id=f"id-{random.randint(1, 100)}",
            lat=random.uniform(-90, 90),
            lon=random.uniform(-180, 180),
            metrics={
                "temperature": random.uniform(-20, 80),
                "voltage": random.uniform(10.0, 14.0),
                "current": random.uniform(0.0, 50.0),
                "vibration": random.uniform(0.0, 5.0),
                "cpu_load": random.uniform(0.0, 100.0),
            },
        )
        for i in range(n_events)
    )
    # with ProfilerContext("parallel_features"):
    count = 0
    for event in process_pipeline(events):
        count += 1
        if count % 10_000 == 0:
            log.info("progress", processed=count)

    log.info("demo_complete", processed=count)


if __name__ == "__main__":
    demo_pipeline()
