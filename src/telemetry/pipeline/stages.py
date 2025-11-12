from telemetry.pipeline.schema import CleanEvent, FeatureRow
from telemetry.utils.metrics import inc, time_block
from telemetry.utils.decorators import logged
from typing import Iterable, Iterator, Dict


@logged(stage="validation")
def validate_ranges(events: Iterable[CleanEvent]) -> Iterator[CleanEvent]:
    for event in events:
        m = event.metrics or {}
        is_valid = True
        reason = None

        lat, lon = event.lat, event.lon
        temp = m.get("temperature")
        voltage = m.get("voltage")
        current = m.get("current")
        vibration = m.get("vibration")
        cpu_load = m.get("cpu_load")

        if lat < -90 or lat > 90 or lon < -180 or lon > 180:
            is_valid = False
            reason = "invalid coordinates"

        if temp is not None and (temp < -20 or temp > 80):
            is_valid = False
            reason = "temperature out of range"

        if voltage is not None and (voltage < 10 or voltage > 14):
            is_valid = False
            reason = "voltage out of range"

        if current is not None and (current < 0 or current > 50):
            is_valid = False
            reason = "current out of range"

        if vibration is not None and (vibration < 0 or vibration > 5):
            is_valid = False
            reason = "vibration out of range"

        if cpu_load is not None and (cpu_load < 0 or cpu_load > 100):
            is_valid = False
            reason = "cpu load out of range"

        yield CleanEvent(
            timestamp=event.timestamp,
            sensor_id=event.sensor_id,
            lat=event.lat,
            lon=event.lon,
            metrics=event.metrics,
            is_valid=is_valid,
            reason=reason,
        )


@logged(stage="normalization")
def normalize_units(events: Iterable[CleanEvent]) -> Iterator[CleanEvent]:
    for event in events:
        m = dict(event.metrics or {})

        if "temperature" in m and m["temperature"] is not None:
            m["temperature"] = m["temperature"] + 273.15

        if "cpu_load" in m and m["cpu_load"] is not None:
            m["cpu_load"] = m["cpu_load"] / 100.0

        event.metrics = m
        yield event


@logged(stage="enrichment")
def enrich_geo(events: Iterable[CleanEvent]) -> Iterator[CleanEvent]:
    for event in events:
        lat, lon = event.lat, event.lon
        geo_id = (
            hash((round(lat, 2), round(lon, 2)))
            if lat is not None and lon is not None
            else None
        )
        m = dict(event.metrics or {})
        m["geo_id"] = geo_id
        event.metrics = m
        yield event


@logged(stage="feature extraction")
def feature_extraction(
    events: Iterable[CleanEvent], window: int = 5
) -> Iterator[FeatureRow]:
    state: Dict[str, Dict[str, list[float] | float | None]] = {}
    for e in events:
        m = e.metrics or {}
        sid = e.sensor_id

        s = state.setdefault(
            sid, {"temp_buf": [], "last_current": None, "last_temp": None}
        )

        tK = m.get("temperature")
        cur = m.get("current")
        vol = m.get("voltage")

        if tK is not None:
            buf = s["temp_buf"]
            buf.append(tK)
            if len(buf) > window:
                buf.pop(0)
            rolling_mean_temp = sum(buf) / len(buf)
            delta_temp = (tK - s["last_temp"]) if s["last_temp"] is not None else 0.0
            s["last_temp"] = tK
        else:
            rolling_mean_temp = None
            delta_temp = None

        if cur is not None:
            delta_current = (
                (cur - s["last_current"]) if s["last_current"] is not None else 0.0
            )
            s["last_current"] = cur
        else:
            delta_current = None

        power = (vol * cur) if (vol is not None and cur is not None) else None

        derived = {
            "rolling_mean_temp": rolling_mean_temp,
            "delta_temp": delta_temp,
            "delta_current": delta_current,
            "power": power,
            "load_ratio": (
                (m.get("cpu_load") / 100.0) if m.get("cpu_load") is not None else None
            ),
        }

        yield FeatureRow(
            timestamp=e.timestamp,
            sensor_id=e.sensor_id,
            lat=e.lat,
            lon=e.lon,
            metrics=m,
            is_valid=e.is_valid,
            reason=e.reason,
            derived_features=derived,
        )
