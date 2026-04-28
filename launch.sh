#!/usr/bin/env bash
# launch.sh - Boots the Voiceover Studio FastAPI server and serves the frontend.

set -e

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
cd "$SCRIPT_DIR"

VOICEOVER_HOST="${VOICEOVER_HOST:-127.0.0.1}"
VOICEOVER_PORT="${VOICEOVER_PORT:-7860}"

if [ ! -d "frontend/dist" ]; then
    echo "Frontend bundle missing - building it now..."
    if [ ! -d "frontend/node_modules" ]; then
        ( cd frontend && npm install )
    fi
    ( cd frontend && npm run build )
fi

echo "Starting Voiceover Studio at http://${VOICEOVER_HOST}:${VOICEOVER_PORT}"
exec python3 -m uvicorn backend.main:app \
    --host "$VOICEOVER_HOST" \
    --port "$VOICEOVER_PORT" \
    --no-server-header
