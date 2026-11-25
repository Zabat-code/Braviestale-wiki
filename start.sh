#!/bin/bash
# ============================================================
# Braviestale Fandom Wiki - Launcher
# ============================================================

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PORT=8080

# Check if server is already running
if curl -s "http://localhost:${PORT}/api/stats" >/dev/null 2>&1; then
    echo "🗡️ Braviestale Wiki ya está en ejecución en http://localhost:${PORT}"
else
    echo "🗡️ Iniciando servidor local de Braviestale Wiki en puerto ${PORT}..."
    cd "$SCRIPT_DIR" || exit 1
    python3 server.py > server.log 2>&1 &
    sleep 1
fi

# Open browser
if which xdg-open >/dev/null 2>&1; then
    xdg-open "http://localhost:${PORT}" >/dev/null 2>&1 &
elif which sensible-browser >/dev/null 2>&1; then
    sensible-browser "http://localhost:${PORT}" >/dev/null 2>&1 &
fi

echo "✅ Wiki abierta en http://localhost:${PORT}"
