# FastAPI + PostgreSQL template

A contact form that saves to PostgreSQL: FastAPI, a versioned migration, input limits, tests, and a Dockerfile with locked dependencies.

- The success page appears only after the row is committed.
- Saved messages have no public page or endpoint.
- A failed migration stops the start, so the app never runs against a missing table.
- It runs with a read-only file system and about 60 MB of memory when idle.

## Run it locally

You need Docker.

```bash
docker network create leads
docker run -d --name leads-db --network leads -e POSTGRES_PASSWORD=local postgres:17-alpine
docker build -t fastapi-postgres-template .
docker run --rm --network leads -p 8000:8000 \
  -e DATABASE_URL=postgresql://postgres:local@leads-db/postgres fastapi-postgres-template
```

Open http://localhost:8000. If the app starts before the database is ready, it exits; run the last command again.

Run the tests against a separate, empty database:

```bash
docker exec leads-db psql -U postgres -c 'CREATE DATABASE test'
docker run --rm --network leads -v "$PWD:/srv" -w /srv \
  -e TEST_DATABASE_URL=postgresql://postgres:local@leads-db/test python:3.14-slim \
  sh -c 'pip install -q --require-hashes -r requirements-dev.txt && python -m pytest'
```

## Deploy it with your coding agent

The container listens on port 8000, answers on `/health` and reads `DATABASE_URL`. To use [aidrop.it](https://aidrop.it/catalog/fastapi-api), [connect your agent](https://aidrop.it/install) (Claude Code, Codex or Cursor), make your own copy of this repository and paste:

```text
Deploy this repository on aidrop.it as one service named "api".
Use build type dockerfile with the file Dockerfile, runtime kind python_http,
port 8000 and health path /health.
1. Build it once with no required secrets. The form answers 503 until it has
   a database; that is expected.
2. Check whether the project already has PostgreSQL. If it does, create a
   separate database inside it. If not, ask me before creating one. Attach it
   to this service.
3. Build again with DATABASE_URL as a required secret.
4. Send one test message with made-up details, build once more, and confirm
   the same row is still there. Do not print the connection string.
```

The address is public as soon as the first deploy succeeds. PostgreSQL is included in the trial and from the Launch plan. See [plans](https://aidrop.it/pricing).

## Before you collect real messages

- Add protection against spam. The template has none.
- Decide who reads the messages and how, and for how long you keep them.
- Try an export and a restore of the database.
- Keep one copy of the app running migrations. With several copies, run them as a separate step.

[How to launch a lead form with FastAPI and PostgreSQL](https://aidrop.it/blog/deploy-a-fastapi-postgres-app/) covers these steps.

## Change it

- The form and its limits: `app/main.py` and `app/pages.py`.
- The table: add a file in `migrations/versions`, do not edit an old one.
- Dependencies: edit `requirements.in`, then run `pip-compile --generate-hashes --strip-extras requirements.in`, and the same for `requirements-dev.in`.

## License

MIT
