#!/bin/sh
set -e

if [ "$DATABASE" = "postgres" ]; then
    echo "Waiting for PostgreSQL at $SQL_HOST:$SQL_PORT..."

    while ! nc -z "$SQL_HOST" "$SQL_PORT"; do
        sleep 0.5
    done

    echo "PostgreSQL started"
fi

cd src
if [ "$1" = "daphne" ] || [ -z "$1" ]; then
    echo "Applying database migrations..."
    python manage.py migrate --noinput

    echo "Collecting static files..."
    python manage.py collectstatic --noinput

    echo "Creating superuser if not exists..."
    python manage.py createsuperuser_if_not_exists

    echo "Creating seed data..."
    python manage.py seed_restaurant_data

    echo "Starting Daphne (ASGI)..."
    exec daphne -b 0.0.0.0 -p 8000 config.asgi:application
else
    echo "Running command: $@"
    exec "$@"
fi