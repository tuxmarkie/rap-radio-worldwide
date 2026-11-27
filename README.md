# Rap Radio Worldwide

A native PySide6 internet-radio desktop app for KDE Plasma / Linux. This first desktop build preserves the original project's English-language Radio Browser discovery (rap, hip-hop, hiphop, hip hop, urban, trap, old-school hip-hop, underground hip-hop, gangsta rap, R&B, grime and drum-and-bass), while replacing Flask and the browser UI with a Qt window.

## Features in this first build

- Background discovery of English-language stations through the Radio Browser API.
- Search, genre filter and sorting by popularity, name, bitrate or country.
- Native stream playback through Qt Multimedia.
- Add custom stations and save favourites in a local SQLite database.
- System tray menu and close-to-tray behaviour.
- KDE tray notifications for available track metadata and playback errors.
- Light interface.

The Radio Browser service and individual station streams are third-party services. Station availability and metadata vary. Not every station supplies now-playing metadata.

## Install on Kubuntu 26.04 / KDE Plasma

Recommended: use Kubuntu's packaged Qt bindings so the app uses the system Qt libraries.

```bash
sudo apt update
sudo apt install python3 python3-venv python3-pyside6.qtwidgets python3-pyside6.qtmultimedia python3-requests
```

Then, from this directory:

```bash
python3 -m venv .venv --system-site-packages
source .venv/bin/activate
python3 main.py
```

If your Kubuntu repositories use a different PySide6 package split, search with `apt search pyside6` and install the QtWidgets and QtMultimedia bindings. Alternatively, in a separate virtual environment use `python -m pip install PySide6 requests`.

## Usage

- Double-click a station to play it.
- Use the search, genre and sort controls to narrow the list.
- Click the star in the final column to toggle favourite status.
- Right-click a station for playback, favourite, edit or delete actions (editing and deleting are available for custom stations). 
- Click **Add station** to save a custom stream URL.
- Click **Discover stations** to refresh the Radio Browser results.
- Closing the window hides it to the system tray when a tray is available. Use the tray menu to show the window or quit.

## Data location

The SQLite database is stored in the platform application-data directory returned by Qt (`QStandardPaths.AppDataLocation`). It is not stored inside the project directory.

## Project layout

```text
app/          Main window, dialogs and theme
player/       Qt Multimedia playback wrapper
stations/     Radio Browser discovery worker
database/     SQLite persistence
packaging/    Initial packaging notes and manifest location
legacy_rap_radio.py  Original Flask/browser script, retained for reference
```

## Packaging status

The source is structured for later AppImage and Flatpak packaging, but those packages are **not built or validated yet**. Packaging needs to bundle Qt plugins and multimedia backend dependencies and should be tested on a clean Kubuntu installation before public release. See `packaging/`.

## Licence

No licence has been selected. Choose a licence before publishing or redistributing the project. The original script is retained as `legacy_rap_radio.py`.
