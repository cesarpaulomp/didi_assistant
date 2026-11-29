import sqlite3

import pytest

from src.database.settings_repository import (
    InMemorySettingsRepository,
    SqliteSettingsRepository,
)


def test_inmemory_crud():
    repo = InMemorySettingsRepository()
    assert repo.get("k") is None
    assert repo.has("k") is False
    repo.set("k", "v")
    assert repo.get("k") == "v"
    assert repo.has("k") is True
    assert repo.all() == {"k": "v"}
    repo.set_many({"a": "1", "b": "2"})
    assert repo.get("a") == "1"
    assert repo.get("b") == "2"


def test_sqlite_crud(tmp_path):
    db = str(tmp_path / "t.db")
    repo = SqliteSettingsRepository(db)
    assert repo.get("k") is None
    repo.set("k", "v")
    assert repo.get("k") == "v"
    assert repo.has("k") is True
    repo.set_many({"a": "1"})
    assert repo.get("a") == "1"
    assert "k" in repo.all()
    repo.close()


def test_sqlite_usable_from_other_threads(tmp_path):
    import threading

    repo = SqliteSettingsRepository(str(tmp_path / "threads.db"))
    errors: list[BaseException] = []

    def worker() -> None:
        try:
            repo.set("device_name", "Didi Sala")
            assert repo.get("device_name") == "Didi Sala"
            repo.set_many({"a": "1"})
            assert repo.has("a") is True
            assert "device_name" in repo.all()
        except BaseException as exc:  # noqa: BLE001
            errors.append(exc)

    thread = threading.Thread(target=worker)
    thread.start()
    thread.join()
    repo.close()
    assert errors == []


def test_sqlite_from_connection():
    conn = sqlite3.connect(":memory:")
    repo = SqliteSettingsRepository.from_connection(conn)
    repo.set("k", "v")
    assert repo.get("k") == "v"
    assert repo.has("x") is False
    repo.close() if hasattr(repo, "close") else None
    conn.close()
