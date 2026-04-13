#!/bin/sh
set -e

echo "Running DB migrations..."
alembic upgrade head

echo "Starting server..."
if [ "$ENVIRONMENT" = "development" ]; then
    exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
else
    exec gunicorn app.main:app \
        -k uvicorn.workers.UvicornWorker \
        --workers 2 \
        --bind 0.0.0.0:8000 \
        --access-logfile - \
        --error-logfile -
fi
