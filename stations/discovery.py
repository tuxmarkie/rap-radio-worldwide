import re
import requests

from PySide6.QtCore import QObject, Signal, Slot


API = "https://de1.api.radio-browser.info/json/stations/search"

TAGS = [
    "rap",
    "hip-hop",
    "hiphop",
    "hip hop",
    "urban",
    "old-school-hip-hop",
    "underground-hip-hop",
    "gangsta-rap",
]

# Additional stations to look up directly by name.
NAME_SEARCHES = [
    "GotRadio Hip Hop Stop",
    "Planet HipHop",
]

HEADERS = {
    "User-Agent": "RapRadioWorldwide/1.2 (PySide6 desktop app)"
}

EXCLUDED_GENRES = re.compile(
    r"\bjazz\b|"
    r"\br\s*&\s*b\b|\brnb\b|"
    r"rhythm\s*(?:&|and)\s*blues|"
    r"\bhouse\b|"
    r"\bcountry\b|"
    r"\b80s\b|\b80's\b|\beighties\b|"
    r"\bbass\b|\bbassline\b|"
    r"\bdrum\b|\bdrums\b|"
    r"\bgospel\b|"
    r"\bchristian\b",
    re.IGNORECASE,
)

ALLOWED_GENRES = re.compile(
    r"\brap\b|"
    r"hip[\s-]?hop|"
    r"\burban\b",
    re.IGNORECASE,
)


def excluded_station(item):
    name = item.get("name") or ""
    tags = item.get("tags") or ""

    searchable = f"{name} {tags}"

    if EXCLUDED_GENRES.search(searchable):
        return True

    if not ALLOWED_GENRES.search(searchable):
        return True

    return False


class DiscoveryWorker(QObject):
    finished = Signal(list)
    progress = Signal(str)
    failed = Signal(str)

    @Slot()
    def run(self):
        try:
            found = {}

            searches = (
                [{"tag": tag} for tag in TAGS]
                + [{"name": name} for name in NAME_SEARCHES]
            )

            with requests.Session() as session:
                session.headers.update(HEADERS)

                for search in searches:
                    description = next(iter(search.values()))

                    self.progress.emit(
                        f"Discovering {description} stations..."
                    )

                    offset = 0

                    while True:
                        params = {
                            **search,
                            "language": "english",
                            "hidebroken": "true",
                            "order": "votes",
                            "reverse": "true",
                            "limit": 500,
                            "offset": offset,
                        }

                        response = session.get(
                            API,
                            params=params,
                            timeout=25,
                        )

                        response.raise_for_status()
                        results = response.json()

                        for item in results:
                            uuid = item.get("stationuuid")

                            stream = (
                                item.get("url_resolved")
                                or item.get("url")
                            )

                            language = (
                                item.get("language") or ""
                            ).lower()

                            if not uuid or not stream:
                                continue

                            if item.get("lastcheckok") != 1:
                                continue

                            if "english" not in language:
                                continue

                            if excluded_station(item):
                                continue

                            found.setdefault(uuid, {
                                "id": uuid,
                                "name": item.get("name")
                                or "Unknown station",
                                "country": item.get("country")
                                or "Unknown",
                                "tags": item.get("tags") or "",
                                "favicon": item.get("favicon") or "",
                                "stream": stream,
                                "homepage": item.get("homepage") or "",
                                "bitrate": item.get("bitrate") or 0,
                                "codec": item.get("codec") or "",
                                "votes": item.get("votes") or 0,
                                "is_favorite": 0,
                                "is_custom": 0,
                            })

                        if len(results) < 500 or offset >= 4500:
                            break

                        offset += 500

            stations = sorted(
                found.values(),
                key=lambda station: int(
                    station.get("votes") or 0
                ),
                reverse=True,
            )

            self.finished.emit(stations)

        except Exception as exc:
            self.failed.emit(str(exc))
