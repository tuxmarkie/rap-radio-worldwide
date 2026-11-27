#!/usr/bin/env bash
set -e
APP_DIR="$(cd "$(dirname "$0")" && pwd)"
ICON_DIR="$HOME/.local/share/icons/hicolor/512x512/apps"
mkdir -p "$ICON_DIR"
cp "$APP_DIR/assets/rap-radio-worldwide-icon.png" "$ICON_DIR/rap-radio-worldwide.png"
echo "Rap Radio Worldwide icon installed. Restart the app to see it."
