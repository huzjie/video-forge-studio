#!/bin/sh
set -e

# VideoForge Studio entrypoint
# - Waits for PostgreSQL & Redis to be reachable
# - Applies alembic migrations
# - Creates admin user
# - Starts the server

echo "[entrypoint] Waiting for services..."

wait_for() {
  local host="$1" port="$2" name="$3"
  local i=0
  until (echo > /dev/tcp/"$host"/"$port") 2>/dev/null; do
    i=$((i+1))
    if [ "$i" -gt 60 ]; then
      echo "[entrypoint] ERROR: $name ($host:$port) not ready after 60s" >&2
      exit 1
    fi
    echo "[entrypoint] Waiting for $name ($host:$port)..."
    sleep 1
  done
  echo "[entrypoint] $name is up."
}

if [ -n "$VIDEOFORGE_DB_HOST" ]; then
  wait_for "$VIDEOFORGE_DB_HOST" "${VIDEOFORGE_DB_PORT:-5432}" "PostgreSQL"
fi
if [ -n "$VIDEOFORGE_REDIS_HOST" ]; then
  wait_for "$VIDEOFORGE_REDIS_HOST" "${VIDEOFORGE_REDIS_PORT:-6379}" "Redis"
fi

echo "[entrypoint] Running database migrations..."
alembic upgrade head || echo "[entrypoint] WARN: alembic migration failed (continuing)"

echo "[entrypoint] Ensuring admin user..."
python -m videoforge.cli.commands.init ensure-admin || true

echo "[entrypoint] Starting $*"
exec "$@"
