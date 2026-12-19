from alembic import context

from app.database import database_url, make_engine

url = database_url()
if url is None:
    raise SystemExit("DATABASE_URL is not set")

engine = make_engine(url)
with engine.connect() as connection:
    context.configure(connection=connection)
    with context.begin_transaction():
        context.run_migrations()
engine.dispose()
