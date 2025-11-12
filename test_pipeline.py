import pytest
from src.telemetry.ingest.models import RawEvent
from src.telemetry.pipeline.main import process_pipeline


@pytest.fixture
def raw_events():
    return [
        RawEvent(
            0,
            "id-1",
            45.0,
            20.0,
            {"temperature": 25, "voltage": 12.5, "current": 10, "cpu_load": 50},
        ),
        RawEvent(
            0,
            "id-2",
            48.5,
            19.5,
            {"temperature": 30, "voltage": 13.8, "current": 15, "cpu_load": 80},
        ),
        RawEvent(
            0,
            "id-3",
            95.0,
            10.0,
            {"temperature": 20, "voltage": 12.0, "current": 5, "cpu_load": 40},
        ),
        RawEvent(
            0,
            "id-4",
            40.0,
            -200.0,
            {"temperature": 22, "voltage": 11.8, "current": 8, "cpu_load": 60},
        ),
        RawEvent(
            0,
            "id-5",
            30.0,
            30.0,
            {"temperature": -50, "voltage": 12.0, "current": 10, "cpu_load": 40},
        ),
        RawEvent(
            0,
            "id-6",
            32.0,
            31.0,
            {"temperature": 120, "voltage": 12.0, "current": 10, "cpu_load": 40},
        ),
        RawEvent(
            0,
            "id-7",
            10.0,
            10.0,
            {"temperature": 25, "voltage": 8.5, "current": 20, "cpu_load": 30},
        ),
        RawEvent(
            0,
            "id-8",
            12.0,
            12.0,
            {"temperature": 25, "voltage": 15.5, "current": 20, "cpu_load": 30},
        ),
        RawEvent(
            0,
            "id-9",
            22.0,
            22.0,
            {"temperature": 25, "voltage": 12.0, "current": -5, "cpu_load": 50},
        ),
        RawEvent(
            0,
            "id-10",
            23.0,
            23.0,
            {"temperature": 25, "voltage": 12.0, "current": 60, "cpu_load": 50},
        ),
        RawEvent(
            0,
            "id-11",
            35.0,
            35.0,
            {
                "temperature": 25,
                "voltage": 12.0,
                "current": 10,
                "vibration": -1.0,
                "cpu_load": 50,
            },
        ),
        RawEvent(
            0,
            "id-12",
            36.0,
            36.0,
            {
                "temperature": 25,
                "voltage": 12.0,
                "current": 10,
                "vibration": 8.0,
                "cpu_load": 50,
            },
        ),
        RawEvent(
            0,
            "id-13",
            40.0,
            40.0,
            {"temperature": 25, "voltage": 12.0, "current": 10, "cpu_load": -5},
        ),
        RawEvent(
            0,
            "id-14",
            41.0,
            41.0,
            {"temperature": 25, "voltage": 12.0, "current": 10, "cpu_load": 120},
        ),
        RawEvent(
            0,
            "id-15",
            50.0,
            10.0,
            {"temperature": 25, "voltage": 12.5, "current": 10, "cpu_load": 50},
        ),
        RawEvent(
            0,
            "id-16",
            -91.0,
            20.0,
            {"temperature": 200, "voltage": 5, "current": -10, "cpu_load": 110},
        ),
    ]


def test_pipeline_validation_and_enrichment(raw_events):
    output = list(process_pipeline(raw_events))
    assert len(output) == len(raw_events)
    assert all("power" in (e.derived_features or {}) for e in output)
    assert any(not e.is_valid for e in output)
    for e in output:
        if e.is_valid:
            assert 273 <= e.metrics["temperature"] <= 400
            assert 0 <= e.metrics["cpu_load"] <= 1
