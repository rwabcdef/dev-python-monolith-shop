"""Dapper-style data access on top of SQLAlchemy Core.

You write the SQL; this module runs it with named parameters (``:name``) and
maps the result rows onto Pydantic models by column name - the same idea as
Dapper's ``Query<T>`` in .NET.  No ORM sessions, no generated SQL.

Note: ``:name`` is the parameter marker, so use ``CAST(x AS type)`` rather
than the ``x::type`` shorthand in SQL strings.
"""
from collections.abc import Iterator
from functools import lru_cache
from typing import Any, TypeVar

from pydantic import BaseModel
from sqlalchemy import Connection, Engine, create_engine, text

from app.config import get_settings

T = TypeVar("T", bound=BaseModel)


@lru_cache
def get_engine() -> Engine:
    return create_engine(get_settings().database_url, pool_pre_ping=True)


class Db:
    """A thin wrapper around one open connection/transaction."""

    def __init__(self, conn: Connection):
        self.conn = conn

    def query(self, model: type[T], sql: str, **params: Any) -> list[T]:
        rows = self.conn.execute(text(sql), params).mappings().all()
        return [model.model_validate(dict(row)) for row in rows]

    def query_one(self, model: type[T], sql: str, **params: Any) -> T | None:
        row = self.conn.execute(text(sql), params).mappings().first()
        return model.model_validate(dict(row)) if row is not None else None

    def scalar(self, sql: str, **params: Any) -> Any:
        return self.conn.execute(text(sql), params).scalar()

    def execute(self, sql: str, **params: Any) -> int:
        """Run INSERT/UPDATE/DELETE; returns the number of affected rows."""
        return self.conn.execute(text(sql), params).rowcount


def get_db() -> Iterator[Db]:
    """FastAPI dependency: one transaction per request.

    Commits when the request handler succeeds, rolls back if it raises.
    """
    with get_engine().begin() as conn:
        yield Db(conn)
