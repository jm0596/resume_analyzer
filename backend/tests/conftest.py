import pytest


@pytest.fixture(autouse=True)
def database_path(tmp_path, monkeypatch):
    """Give every test its own empty database so tests never touch the real one."""
    path = tmp_path / "data" / "analyses.db"
    monkeypatch.setenv("DATABASE_PATH", str(path))
    return path
