"""Settings persistence repository (SQLite + in-memory)."""
from __future__ import annotations

import sqlite3
from typing import Protocol


class ISettingsRepository(Protocol):
    def get(self, key: str) -> str | None: ...

    def set(self, key: str, value: str) -> None: ...

    def set_many(self, entries: dict[str, str]) -> None: ...

    def all(self) -> dict[str, str]: ...

    def has(self, key: str) -> bool: ...


class InMemorySettingsRepository:
    def __init__(self) -> None:
        self._store: dict[str, str] = {}

    def get(self, key: str) -> str | None:
        return self._store.get(key)

    def set(self, key: str, value: str) -> None:
        self._store[key] = value

    def set_many(self, entries: dict[str, str]) -> None:
        self._store.update(entries)

    def all(self) -> dict[str, str]:
        return dict(self._store)

    def has(self, key: str) -> bool:
        return key in self._store


class SqliteSettingsRepository:
    def __init__(self, db_path: str) -> None:
        self._db = sqlite3.connect(db_path)
        self._db.execute(
            "CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL, "
            "updated_at DATETIME DEFAULT CURRENT_TIMESTAMP)"
        )
        self._db.commit()

    @classmethod
    def from_connection(cls, conn: sqlite3.Connection) -> "SqliteSettingsRepository":
        instance = cls.__new__(cls)
        instance._db = conn
        conn.execute(
            "CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL, "
            "updated_at DATETIME DEFAULT CURRENT_TIMESTAMP)"
        )
        conn.commit()
        return instance

    def get(self, key: str) -> str | None:
        row = self._db.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
        return row[0] if row else None

    def set(self, key: str, value: str) -> None:
        self._db.execute(
            "INSERT INTO settings (key, value, updated_at) VALUES (?, ?, CURRENT_TIMESTAMP) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = CURRENT_TIMESTAMP",
            (key, value),
        )
        self._db.commit()

    def set_many(self, entries: dict[str, str]) -> None:
        with self._db:
            for key, value in entries.items():
                self._db.execute(
                    "INSERT INTO settings (key, value, updated_at) VALUES (?, ?, CURRENT_TIMESTAMP) "
                    "ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = CURRENT_TIMESTAMP",
                    (key, value),
                )

    def all(self) -> dict[str, str]:
        rows = self._db.execute("SELECT key, value FROM settings").fetchall()
        return {row[0]: row[1] for row in rows}

    def has(self, key: str) -> bool:
        row = self._db.execute("SELECT 1 FROM settings WHERE key = ?", (key,)).fetchone()
        return row is not None

    def close(self) -> None:
        self._db.close()
