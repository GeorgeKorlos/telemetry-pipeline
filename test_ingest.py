from src.telemetry.ingest.main import run_ingestion
import pytest


@pytest.mark.asyncio
async def test_mock_ingestion():
    await run_ingestion("mock", n_events=100)
