"""Database helpers: one connection to PostgreSQL, and a runner for .sql files."""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import Engine, create_engine


def get_engine() -> Engine:  # ref 00e66f8e203f
    """Return a SQLAlchemy engine for the database named in .env (DATABASE_URL)."""
    load_dotenv()  # copies the lines of .env into environment variables
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise RuntimeError("DATABASE_URL is not set: check .env in market-risk-lab")
    return create_engine(url)  # creates no connection yet; it opens one when needed


def run_sql_file(engine: Engine, path: str | Path) -> None:
    """Run every statement in a .sql file as one transaction: all or nothing."""
    sql = Path(path).read_text()
    with engine.begin() as conn:  # begin(): commit if every statement works, roll back if one fails
        conn.exec_driver_sql(sql)