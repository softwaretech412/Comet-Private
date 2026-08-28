"""Database engine and session management."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.database.models import Base
from app.utils.helpers import get_database_path


_engine: Engine | None = None
_SessionLocal = None


def _sqlite_url(db_path: Path) -> str:
    """Build a Windows-safe SQLite URL."""
    return f"sqlite:///{db_path.as_posix()}"


def _apply_sqlite_pragmas(dbapi_connection, _connection_record) -> None:
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    try:
        cursor.execute("PRAGMA journal_mode=WAL")
    except sqlite3.OperationalError:
        cursor.execute("PRAGMA journal_mode=DELETE")
    cursor.close()


def reset_engine() -> None:
    global _engine, _SessionLocal
    if _engine is not None:
        _engine.dispose()
    _engine = None
    _SessionLocal = None


def recover_database(db_path: Path | None = None) -> bool:
    """Attempt to recover a locked or stale WAL database."""
    path = db_path or get_database_path()
    if not path.exists():
        return True

    try:
        conn = sqlite3.connect(str(path), timeout=5)
        conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        conn.close()
        return True
    except sqlite3.Error:
        pass

    for suffix in ("-wal", "-shm"):
        sidecar = Path(f"{path}{suffix}")
        if sidecar.exists():
            try:
                sidecar.unlink()
            except OSError:
                return False
    return True


def get_engine():
    global _engine, _SessionLocal
    if _engine is None:
        db_path = get_database_path()
        db_path.parent.mkdir(parents=True, exist_ok=True)

        _engine = create_engine(
            _sqlite_url(db_path),
            echo=False,
            connect_args={"check_same_thread": False, "timeout": 30},
        )
        event.listen(_engine, "connect", _apply_sqlite_pragmas)
        _SessionLocal = sessionmaker(bind=_engine, autoflush=False, autocommit=False)
    return _engine


def init_database() -> None:
    db_path = get_database_path()
    if not recover_database(db_path):
        raise RuntimeError(f"Could not access the database at {db_path}")
    reset_engine()
    engine = get_engine()
    Base.metadata.create_all(engine)


def get_session_factory():
    get_engine()
    return _SessionLocal


@contextmanager
def get_session() -> Generator[Session, None, None]:
    factory = get_session_factory()
    session = factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
