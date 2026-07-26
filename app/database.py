from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import declarative_base, sessionmaker

from .config import settings

# The connection details SQLAlchemy uses to reach Postgres.
# We use URL.create() instead of an f-string because it correctly escapes
# special characters in the password (like #, @, :, /). Building the URL by
# hand would break on those — e.g. a '#' would be read as a URL fragment and
# silently truncate the password.
SQLALCHEMY_DATABASE_URL = URL.create(
    drivername="postgresql+psycopg2",
    username=settings.database_username,
    password=settings.database_password,
    host=settings.database_hostname,
    port=int(settings.database_port),
    database=settings.database_name,
)

# The engine manages the actual pool of connections to Postgres.
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# A "session" is one conversation with the database. SessionLocal is a factory
# that produces new sessions on demand.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Every ORM model class will inherit from Base. SQLAlchemy uses this to know
# which Python classes map to which database tables.
Base = declarative_base()


def get_db():
    """
    FastAPI dependency that hands a database session to a route, then
    guarantees it gets closed afterwards — even if the route raises an error.

    The `yield` is what makes this work: everything before it runs BEFORE the
    route, everything after it runs AFTER the response is sent.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()