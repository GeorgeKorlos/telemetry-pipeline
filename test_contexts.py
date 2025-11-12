from src.telemetry.utils.contexts import FileSink, ProfilerContext, NetworkSession
import requests


def test_filesink_lifecycle(tmp_path):
    file_path = tmp_path / "sample.txt"
    with FileSink(file_path, mode="w") as f:
        f.write("Hello")
    assert file_path.exists()
    assert file_path.read_text() == "Hello"


def test_networksession_lifecycle(monkeypatch):
    called = {}

    def fake_close(self):
        called["done"] = True

    monkeypatch.setattr(requests.Session, "close", fake_close)

    with NetworkSession() as session:
        assert isinstance(session, requests.Session)

    assert "done" in called


def test_profilercontext_lifecycle(tmp_path, monkeypatch):
    reports_dir = tmp_path / "reports"
    monkeypatch.chdir(tmp_path)
    label = "testcase"
    with ProfilerContext(label):
        sum(range(1000))
    profile_path = reports_dir / f"{label}_profile.prof"
    assert profile_path.exists()
    assert profile_path.stat().st_size > 0
