import asyncio
from telemetry.utils.logging_utils import get_logger
from telemetry.ingest.producer import produce_events
from telemetry.ingest.consumer import consume_events

log = get_logger(__name__)


async def log_queue_depth(queue):
    while True:
        log.info("queue_depth", size=queue.qsize())
        await asyncio.sleep(0.5)


async def run_ingestion(source: str, n_events: int = 5000):
    start = asyncio.get_event_loop().time()
    queue = asyncio.Queue(maxsize=1000)
    producers = [asyncio.create_task(produce_events(queue, source, n_events))]
    consumers = [asyncio.create_task(consume_events(queue)) for _ in range(5)]

    monitor = asyncio.create_task(log_queue_depth(queue))
    await asyncio.gather(*producers)
    await queue.join()
    for c in consumers:
        c.cancel()
    monitor.cancel()
    elapsed = asyncio.get_event_loop().time() - start
    log.info(
        "throughput_summary", total=n_events, elapsed=elapsed, eps=n_events / elapsed
    )


if __name__ == "__main__":
    import asyncio

    asyncio.run(run_ingestion("mock"))
