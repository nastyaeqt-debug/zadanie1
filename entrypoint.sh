#!/bin/sh

set -e

echo "Waiting for database to be ready..."
# Ждём пока postgres ответит (Задание 1 Healthcheck)
while ! pg_isready -h db -U postgres > /dev/null 2>&1; do
    sleep 1
done
echo "Database is ready!"

# Написать команду, которая запускает миграции автоматически внутри контейнера app перед стартом веб-сервера
# --- Задание 2: Автоматический запуск миграций перед стартом сервера ---
echo "Running Alembic migrations..."
alembic upgrade head
echo "Migrations completed!"

echo "Starting application..."
exec "$@"