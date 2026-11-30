"""SQLAlchemy engine setup and the session every repository call goes through."""
from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, scoped_session, sessionmaker
from sqlalchemy.pool import StaticPool

POSTGRES_SCHEMES = ("postgres://", "postgresql://")
PSYCOPG_SCHEME = "postgresql+psycopg://"
IN_MEMORY_SQLITE_URL = "sqlite://"


class Base(DeclarativeBase):
    pass


# One session per thread; the app removes it after each request.
# expire_on_commit=False keeps saved objects readable for the response.
db_session = scoped_session(sessionmaker(expire_on_commit=False))


def to_sqlalchemy_url(url):
    """Hosts like Neon hand out postgres:// URLs; SQLAlchemy needs the driver named."""
    for scheme in POSTGRES_SCHEMES:
        if url.startswith(scheme):
            return PSYCOPG_SCHEME + url[len(scheme):]
    return url


def create_db_engine(url):
    url = to_sqlalchemy_url(url)
    if not url.startswith("sqlite"):
        # pre_ping: Neon closes idle connections when it scales to zero.
        return create_engine(url, pool_pre_ping=True)

    options = {}
    if url == IN_MEMORY_SQLITE_URL:
        # Every new connection to an in-memory database would see an empty one.
        options = {"poolclass": StaticPool, "connect_args": {"check_same_thread": False}}
    engine = create_engine(url, **options)
    event.listen(engine, "connect", _enable_sqlite_foreign_keys)
    return engine


def _enable_sqlite_foreign_keys(dbapi_connection, _connection_record):
    # SQLite ignores foreign keys unless asked, so cascades would silently not run.
    dbapi_connection.execute("PRAGMA foreign_keys=ON")
