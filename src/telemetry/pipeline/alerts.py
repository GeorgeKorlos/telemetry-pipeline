from telemetry.utils.decorators import logged
from telemetry.utils.logging_utils import get_logger
from telemetry.store.writer import write_alert

log = get_logger(__name__)


@logged(stage="alert_generation")
def generate_alerts(events, score_threshold=0.4):
    for e in events:
        m = e.metrics
        score = m.get("health_score")
        if score is not None and score < score_threshold:
            alert = {
                "sensor_id": e.sensor_id,
                "timestamp": e.timestamp,
                "score": score,
                "type": "low_health_score",
                "message": f"Low health score ({score:.3f})",
            }
            write_alert(alert)
            log.info("alert", **alert)
            yield e
        else:
            yield e
