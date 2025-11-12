import asyncio
from telemetry.utils.logging_utils import get_logger

log = get_logger(__name__)


async def consume_events(queue):
    consumed = 0
    try:
        while True:
            event = await queue.get()
            await asyncio.sleep(0.0001)
            log.info("consumed", event_id=event.sensor_id)
            queue.task_done()
            consumed += 1
    except asyncio.CancelledError:
        log.info("consumer_done", total_consumed=consumed)
    finally:
        log.info("consumer_done", total_consumed=consumed)
