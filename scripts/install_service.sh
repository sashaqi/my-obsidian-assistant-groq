#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PLIST_NAME="com.user.obsidian-assistant.plist"
SRC_PLIST="$REPO_DIR/scripts/$PLIST_NAME"
DEST_PLIST="$HOME/Library/LaunchAgents/$PLIST_NAME"

mkdir -p "$REPO_DIR/logs"

if [ ! -f "$REPO_DIR/.venv/bin/uvicorn" ]; then
    echo "error: $REPO_DIR/.venv/bin/uvicorn not found. Create the venv and install deps first:" >&2
    echo "  python3 -m venv .venv && .venv/bin/pip install -r <(python3 -c \"import tomllib; print('\\n'.join(tomllib.load(open('pyproject.toml','rb'))['project']['dependencies']))\")" >&2
    exit 1
fi

cp "$SRC_PLIST" "$DEST_PLIST"

# Unload first in case it's already registered from a previous install.
launchctl unload "$DEST_PLIST" 2>/dev/null || true
launchctl load "$DEST_PLIST"

echo "Installed and started $PLIST_NAME"
echo "Logs: $REPO_DIR/logs/stdout.log , $REPO_DIR/logs/stderr.log"
echo "Service should be reachable at http://127.0.0.1:8420"
