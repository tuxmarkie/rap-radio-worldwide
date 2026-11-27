\
#!/usr/bin/env bash
set -euo pipefail

APP_NAME="Rap Radio Worldwide"
APP_ID="rap-radio-worldwide"
APP_DIR="$(cd "$(dirname "$0")/../.." && pwd)"
BUILD_DIR="$APP_DIR/build-appimage"
APPDIR="$BUILD_DIR/${APP_ID}.AppDir"
VENV="$BUILD_DIR/venv"
ARCH="$(uname -m)"

if [[ "$ARCH" != "x86_64" ]]; then
  echo "This build script currently targets x86_64 Linux (detected: $ARCH)." >&2
  exit 1
fi

for cmd in python3 curl; do
  command -v "$cmd" >/dev/null || { echo "Missing required command: $cmd" >&2; exit 1; }
done

echo "==> Installing build tools in a private virtual environment"
python3 -m venv "$VENV"
"$VENV/bin/python" -m pip install --upgrade pip
"$VENV/bin/python" -m pip install PyInstaller PySide6 requests

echo "==> Bundling the Python app and Qt/PySide6 plugins"
rm -rf "$APPDIR"
mkdir -p "$APPDIR/usr/bin" "$APPDIR/usr/share/applications" \
         "$APPDIR/usr/share/icons/hicolor/512x512/apps"

"$VENV/bin/pyinstaller" \
  --noconfirm --clean --onedir \
  --name RapRadioWorldwide \
  --distpath "$BUILD_DIR/dist" \
  --workpath "$BUILD_DIR/work" \
  --collect-all PySide6 \
  --collect-all shiboken6 \
  --hidden-import PySide6.QtMultimedia \
  --add-data "$APP_DIR/assets:assets" \
  "$APP_DIR/main.py"

cp -a "$BUILD_DIR/dist/RapRadioWorldwide/." "$APPDIR/usr/bin/"
cp "$APP_DIR/assets/rap-radio-worldwide-icon.png" \
   "$APPDIR/usr/share/icons/hicolor/512x512/apps/rap-radio-worldwide.png"

cat > "$APPDIR/usr/share/applications/rap-radio-worldwide.desktop" <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=Rap Radio Worldwide
Comment=Discover and listen to rap and hip-hop radio stations
Exec=rap-radio-worldwide
Icon=rap-radio-worldwide
Terminal=false
Categories=AudioVideo;Audio;Player;
DESKTOP

cat > "$APPDIR/AppRun" <<'APPRUN'
#!/usr/bin/env bash
HERE="$(dirname "$(readlink -f "$0")")"
export PATH="$HERE/usr/bin:$PATH"
INTERNAL="$HERE/usr/bin/_internal"
export LD_LIBRARY_PATH="$INTERNAL:$HERE/usr/bin${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export QT_PLUGIN_PATH="$INTERNAL/PySide6/Qt/plugins"
export QT_QPA_PLATFORM_PLUGIN_PATH="$INTERNAL/PySide6/Qt/plugins/platforms"
exec "$HERE/usr/bin/RapRadioWorldwide" "$@"
APPRUN
chmod +x "$APPDIR/AppRun"

# AppImage tools look for these at the AppDir root.
cp "$APPDIR/usr/share/applications/rap-radio-worldwide.desktop" "$APPDIR/"
cp "$APPDIR/usr/share/icons/hicolor/512x512/apps/rap-radio-worldwide.png" "$APPDIR/"

echo "==> Downloading the AppImage packager"
TOOL="$BUILD_DIR/appimagetool-x86_64.AppImage"
if [[ ! -x "$TOOL" ]]; then
  curl -L --fail --retry 3 \
    -o "$TOOL" \
    "https://github.com/AppImage/appimagetool/releases/latest/download/appimagetool-x86_64.AppImage"
  chmod +x "$TOOL"
fi

echo "==> Creating the AppImage"
(
  cd "$BUILD_DIR"
  ARCH=x86_64 APPIMAGE_EXTRACT_AND_RUN=1 "$TOOL" "$APPDIR" \
    "$APP_DIR/Rap-Radio-Worldwide-1.2-x86_64.AppImage"
)

echo
echo "Finished: $APP_DIR/Rap-Radio-Worldwide-1.2-x86_64.AppImage"
echo "Test audio playback and the system tray on your Kubuntu machine before relying on this build."
