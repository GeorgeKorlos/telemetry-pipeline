from contextlib import contextmanager
from time import perf_counter
from typing import Dict, Tuple
import threading
from telemetry.utils.logging_utils import get_logger

log = get_logger(__name__)
_lock = threading.Lock()
_counters: Dict[Tuple[str, str], int] = {}
_last_summary_n = 0


def inc(stage: str, key: str, n: int = 1) -> None:
    with _lock:
        _counters[(stage, key)] = _counters.get((stage, key), 0) + n


def snapshot() -> Dict[str, Dict[str, int]]:
    with _lock:
        out: Dict[str, Dict[str, int]] = {}
        for (stage, key), val in _counters.items():
            out.setdefault(stage, {})[key] = val
        return out


def maybe_emit_summary(every_n_events: int, total_processed: int) -> None:
    global _last_summary_n
    if total_processed - _last_summary_n >= every_n_events:
        _last_summary_n = total_processed
        log.info("metrics_summary", metrics=snapshot())


@contextmanager
def time_block(stage: str):
    t0 = perf_counter()
    try:
        yield
    finally:
        dt_ms = (perf_counter() - t0) * 1000.0
        log.info("timing", stage=stage, ms=round(dt_ms, 3))
