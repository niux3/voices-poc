import os
import pytest


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    """Base temporaire pour chaque test, pour ne pas toucher voices.db."""
    db_path = str(tmp_path / "test_voices.db")
    monkeypatch.setenv("DB_PATH", db_path)

    import app.db as db
    db.DB_PATH = db_path
    db.init_db()
    yield
