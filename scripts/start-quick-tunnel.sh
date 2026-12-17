#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="${ROOT}/.venv/bin/python"

if [[ ! -x "${PYTHON}" ]]; then
    PYTHON="python3"
fi

command -v cloudflared >/dev/null 2>&1 || {
    echo "cloudflared не знайдено. Встановіть його з https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/" >&2
    exit 1
}

"${PYTHON}" "${ROOT}/app.py" &
APP_PID=$!
trap 'kill "${APP_PID}" 2>/dev/null || true' EXIT INT TERM

for attempt in $(seq 1 30); do
    if curl --silent --fail http://127.0.0.1:5000/healthz >/dev/null; then
        break
    fi
    sleep 1
done

cloudflared tunnel --no-autoupdate --url http://127.0.0.1:5000
