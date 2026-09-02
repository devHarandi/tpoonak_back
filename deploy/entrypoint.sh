#!/bin/sh
set -e

DB_HOST="${POSTGRES_HOST:-postgres}"
DB_PORT="${POSTGRES_PORT:-5432}"

echo "==> waiting for postgres at ${DB_HOST}:${DB_PORT}"
i=0
until nc -z "$DB_HOST" "$DB_PORT"; do
  i=$((i+1))
  if [ "$i" -gt 60 ]; then
    echo "!! postgres unreachable after 60s" >&2
    exit 1
  fi
  sleep 1
done

if [ "${RUN_MIGRATIONS:-1}" = "1" ]; then
  echo "==> migrate"
  python manage.py migrate --noinput
fi

if [ "${RUN_COLLECTSTATIC:-1}" = "1" ]; then
  echo "==> collectstatic"
  python manage.py collectstatic --noinput
fi

exec "$@"
