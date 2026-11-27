import sqlite3
from pathlib import Path
from PySide6.QtCore import QStandardPaths


class StationDatabase:
    def __init__(self):
        base = Path(QStandardPaths.writableLocation(QStandardPaths.AppDataLocation))
        base.mkdir(parents=True, exist_ok=True)
        self.path = base / "stations.sqlite3"
        self._initialise()

    def connect(self):
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        return db

    def _initialise(self):
        with self.connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS stations (
                id TEXT PRIMARY KEY, name TEXT NOT NULL, country TEXT DEFAULT '',
                tags TEXT DEFAULT '', favicon TEXT DEFAULT '', stream TEXT NOT NULL,
                homepage TEXT DEFAULT '', bitrate INTEGER DEFAULT 0, codec TEXT DEFAULT '',
                votes INTEGER DEFAULT 0, is_favorite INTEGER DEFAULT 0,
                is_custom INTEGER DEFAULT 0
            )""")

    def saved_stations(self):
        with self.connect() as db:
            rows = db.execute("SELECT * FROM stations WHERE is_favorite=1 OR is_custom=1 ORDER BY name COLLATE NOCASE").fetchall()
            return [dict(row) for row in rows]

    def save_station(self, station, favorite=None, custom=None):
        existing = self.get_station(station["id"])
        fav = int(favorite if favorite is not None else (existing or {}).get("is_favorite", 0))
        own = int(custom if custom is not None else (existing or {}).get("is_custom", 0))
        fields = ("id", "name", "country", "tags", "favicon", "stream", "homepage", "bitrate", "codec", "votes")
        values = [station.get(k, "" if k not in ("bitrate", "votes") else 0) for k in fields]
        with self.connect() as db:
            db.execute("""INSERT INTO stations (id,name,country,tags,favicon,stream,homepage,bitrate,codec,votes,is_favorite,is_custom)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET
                name=excluded.name,country=excluded.country,tags=excluded.tags,favicon=excluded.favicon,
                stream=excluded.stream,homepage=excluded.homepage,bitrate=excluded.bitrate,codec=excluded.codec,
                votes=excluded.votes,is_favorite=excluded.is_favorite,is_custom=excluded.is_custom""", values + [fav, own])

    def get_station(self, station_id):
        with self.connect() as db:
            row = db.execute("SELECT * FROM stations WHERE id=?", (station_id,)).fetchone()
            return dict(row) if row else None

    def set_favorite(self, station, favorite):
        self.save_station(station, favorite=int(favorite))
        if not favorite:
            with self.connect() as db:
                db.execute("DELETE FROM stations WHERE id=? AND is_custom=0", (station["id"],))

    def delete_custom(self, station_id):
        with self.connect() as db:
            db.execute("DELETE FROM stations WHERE id=? AND is_custom=1", (station_id,))
