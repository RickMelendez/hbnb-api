FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=5000

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# appuser owns only the working directory, so a local SQLite file can be created
# while the code itself stays read-only.
RUN useradd --create-home appuser && chown appuser /app
USER appuser

EXPOSE 5000

# One worker on purpose: data is in memory, so a second worker would hold a
# different copy and requests would see inconsistent data. Threads handle concurrency.
# exec makes gunicorn PID 1 so it receives the shutdown signal directly.
CMD exec gunicorn "app:create_app()" --workers 1 --threads 4 --bind 0.0.0.0:$PORT
