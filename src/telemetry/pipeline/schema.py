from dataclasses import dataclass
from typing import Dict, Optional


@dataclass
class CleanEvent:
    timestamp: float
    sensor_id: str
    lat: float
    lon: float
    metrics: Dict[str, float]
    reason: Optional[str] = None
    is_valid: bool = True
    derived_features: dict | None = None


@dataclass
class FeatureRow(CleanEvent):
    derived_features: Optional[Dict[str, float]] = None
