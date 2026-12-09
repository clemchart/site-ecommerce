#!/bin/sh
set -e

echo "[entrypoint] Running catalogue migrations..."
echo "[entrypoint] Waiting for Postgres to be available..."
until python - <<'PY'
import socket, os, sys
host = os.getenv('DB_HOST', 'postgres_db')
port = int(os.getenv('DB_PORT', '5432'))
try:
		s = socket.socket()
		s.settimeout(1.0)
		s.connect((host, port))
		s.close()
except Exception:
		sys.exit(1)
sys.exit(0)
PY
do
	echo "[entrypoint] Postgres not ready, sleeping 1s..."
	sleep 1
done

python create_tables.py

echo "[entrypoint] Starting catalogue application"
exec uvicorn app:app --host 0.0.0.0 --port "${PORT:-8000}"