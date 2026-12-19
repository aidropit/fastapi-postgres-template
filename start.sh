#!/bin/sh
# Migrate, then serve. A failed migration stops the start, so the application
# never accepts a form for a table that is not there.
set -eu
if [ -n "${DATABASE_URL:-}" ]; then
  alembic upgrade head
fi
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"
