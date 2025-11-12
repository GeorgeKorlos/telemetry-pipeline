from pathlib import Path
import requests
import cProfile
from .logging_utils import get_logger


class FileSink:
    def __init__(self, path, mode="a", encoding="utf-8"):
        self.path = Path(path)
        self.mode = mode
        self.encoding = encoding
        self.file = None

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.file = open(self.path, self.mode, encoding=self.encoding)
        return self.file

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.file:
            self.file.close()


class NetworkSession:
    def __init__(self):
        self.session = None

    def __enter__(self):
        self.session = requests.Session()
        return self.session

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            self.session.close()


class ProfilerContext:
    def __init__(self, label: str):
        self.label = label
        self.profile = cProfile.Profile()
        reports_dir = Path("reports")
        reports_dir.mkdir(exist_ok=True)
        self.output_path = reports_dir / f"{label}_profile.prof"
        self.log = get_logger(__name__)

    def __enter__(self):
        self.log.info("profile_start", label=self.label)
        self.profile.enable()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.profile.disable()
        self.profile.dump_stats(self.output_path)
        self.log.info("profile_end", label=self.label, output=str(self.output_path))
