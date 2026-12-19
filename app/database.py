import os

from sqlalchemy import Engine, create_engine


def database_url() -> str | None:
    """DATABASE_URL in the form SQLAlchemy needs, or None when it is not set."""
    url = os.environ.get("DATABASE_URL")
    if not url:
        return None
    for prefix in ("postgresql://", "postgres://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url.removeprefix(prefix)
    return url


def make_engine(url: str) -> Engine:
    # A small pool: one process, and a small database next to it.
    # hide_parameters keeps names and emails out of logged database errors.
    return create_engine(
        url,
        pool_size=5,
        max_overflow=0,
        pool_pre_ping=True,
        hide_parameters=True,
        connect_args={"connect_timeout": 5},
    )
