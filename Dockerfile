FROM python:3.14-slim
WORKDIR /srv
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=8000
COPY requirements.txt ./
RUN pip install --no-cache-dir --require-hashes -r requirements.txt
COPY alembic.ini start.sh ./
COPY migrations ./migrations
COPY app ./app
RUN useradd --system --uid 10001 app
USER app
EXPOSE 8000
CMD ["./start.sh"]
