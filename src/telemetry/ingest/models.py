from dataclasses import dataclass
from typing import Dict


@dataclass
class RawEvent:

    timestamp: float
    sensor_id: str
    lat: float
    lon: float
    metrics: Dict[str, float]
