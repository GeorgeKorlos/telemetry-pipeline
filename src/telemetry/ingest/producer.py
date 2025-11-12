import asyncio, random, json, aiofiles
from telemetry.utils.logging_utils import get_logger
from telemetry.ingest.models import RawEvent

log = get_logger(__name__)


async def mock_event():
    await asyncio.sleep(random.uniform(0.05, 0.2))
    return {
        "timestamp": asyncio.get_event_loop().time(),
        "sensor_id": f"id-{random.randint(1, 100)}",
        "lat": random.uniform(-90, 90),
        "lon": random.uniform(-180, 180),
        "metrics": {
            "temperature": random.uniform(-20, 80),
            "voltage": random.uniform(10.0, 14.0),
            "current": random.uniform(0.0, 50.0),
            "vibration": random.uniform(0.0, 5.0),
            "cpu_load": random.uniform(0.0, 100.0),
        },
    }


async def produce_events(queue, source: str, n_events: int = 5000):
    produced = 0
    if source == "mock":
        for _ in range(n_events):
            event_dict = await mock_event()
            event = RawEvent(**event_dict)
            await queue.put(event)
            produced += 1
            if produced % 100 == 0:
                log.info("produced", produced=produced, queue_depth=queue.qsize())
    elif source.endswith(".jsonl"):
        async with aiofiles.open(source, "r") as f:
            async for line in f:
                event_dict = json.loads(line)
                event = RawEvent(**event_dict)
                await queue.put(event)
                produced += 1
                if produced % 100 == 0:
                    log.info("produced", produced=produced, queue_depth=queue.qsize())

    log.info("producer_done", total_produced=produced)
