from pathlib import Path
from pydantic_settings import BaseSettings
from pydantic import AnyUrl


class Settings(BaseSettings):

    LOG_LEVEL: str = "INFO"
    DATA_DIR: Path = Path("data")
    THRESHOLD: float = 2.5
    BATCH_SIZE: int = 500
    API_URL: AnyUrl | None = None

    class Config:
        env_file = ".env"
