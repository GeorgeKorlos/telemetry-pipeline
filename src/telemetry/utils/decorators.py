from telemetry.utils.logging_utils import get_logger
import time
import functools


def timed(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        log = get_logger(func.__module__)
        start = time.perf_counter()
        result = func(*args, **kwargs)
        total = time.perf_counter() - start
        log.info("timed", func=func.__name__, duration=f"{total:.4f}")
        return result

    return wrapper


def logged(stage: str):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            log = get_logger(func.__module__).bind(stage=stage)
            log.info("start")
            try:
                result = func(*args, **kwargs)
                log.info("end", status="ok")
                return result
            except Exception as e:
                log.error("error", error=str(e))
                raise

        return wrapper

    return decorator
