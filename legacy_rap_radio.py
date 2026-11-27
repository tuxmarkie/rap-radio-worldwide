
#!/usr/bin/env python3

import requests
import threading
import webbrowser
import time
from flask import Flask, render_template_string, jsonify, request

app = Flask(__name__)

API = "https://de1.api.radio-browser.info/json/stations/search"

TAGS = [
    "rap",
    "hip-hop",
    "hiphop",
    "hip hop",
    "urban",
    "trap",
    "old-school-hip-hop",
    "underground-hip-hop",
    "gangsta-rap",
    "rnb",
    "grime",
    "drum-and-bass",
]

HEADERS = {
    "User-Agent": "KubuntuRapRadio/1.0"
}

stations_cache = []


def discover_stations():
    """Discover English-language rap and hip-hop stations."""

    found = {}

    for tag in TAGS:
        print(f"Searching: {tag}")

        offset = 0

        while True:
            try:
                response = requests.get(
                    API,
                    params={
                        "tag": tag,
                        "language": "english",
                        "hidebroken": "true",
                        "order": "votes",
                        "reverse": "true",
                        "limit": 500,
                        "offset": offset,
                    },
                    headers=HEADERS,
                    timeout=20,
                )

                response.raise_for_status()
                results = response.json()

                for station in results:
                    uuid = station.get("stationuuid")
                    stream = (
                        station.get("url_resolved")
                        or station.get("url")
                    )

                    if not uuid or not stream:
                        continue

                    if station.get("lastcheckok") != 1:
                        continue

                    if not station.get("language"):
                        continue

                    if "english" not in station["language"].lower():
                        continue

                    if uuid not in found:
                        found[uuid] = {
                            "id": uuid,
                            "name": station.get("name", "Unknown station"),
                            "country": station.get("country", "Unknown"),
                            "tags": station.get("tags", ""),
                            "favicon": station.get("favicon", ""),
                            "stream": stream,
                            "homepage": station.get("homepage", ""),
                            "bitrate": station.get("bitrate", 0),
                            "codec": station.get("codec", ""),
                            "votes": station.get("votes", 0),
                            "clicks": station.get("clickcount", 0),
                        }

                if len(results) < 500:
                    break

                offset += 500

                # Safety limit per genre
                if offset >= 5000:
                    break

            except Exception as error:
                print(f"Error searching {tag}: {error}")
                break

    return sorted(
        found.values(),
        key=lambda s: s["votes"],
        reverse=True
    )


PAGE = r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">

<title>Rap Radio Worldwide</title>

<style>
* {
    box-sizing: border-box;
}

body {
    margin: 0;
    background: #101014;
    color: #fff;
    font-family: Arial, sans-serif;
}

header {
    padding: 30px 4%;
    background: linear-gradient(120deg, #24112f, #111118);
    border-bottom: 1px solid #333;
}

h1 {
    font-size: 32px;
    margin: 0 0 8px;
}

header p {
    color: #aaa;
    margin: 0;
}

.container {
    padding: 25px 4%;
    padding-bottom: 150px;
}

.toolbar {
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
    margin-bottom: 25px;
}

input, select {
    background: #222229;
    color: white;
    border: 1px solid #444;
    padding: 13px;
    border-radius: 8px;
    font-size: 15px;
}

input {
    flex: 1;
    min-width: 200px;
}

button {
    cursor: pointer;
    border: 0;
    border-radius: 7px;
    padding: 10px 16px;
    background: #9d40e9;
    color: white;
    font-weight: bold;
}

button:hover {
    background: #b75cff;
}

.stats {
    color: #aaa;
    margin-bottom: 20px;
}

.grid {
    display: grid;
    grid-template-columns: repeat(
        auto-fill,
        minmax(190px, 1fr)
    );
    gap: 18px;
}

.station {
    background: #1d1d25;
    border: 1px solid #303039;
    border-radius: 12px;
    overflow: hidden;
    transition: 0.2s;
}

.station:hover {
    transform: translateY(-4px);
    border-color: #a34be8;
}

.artwork {
    height: 155px;
    background: linear-gradient(135deg, #542078, #15151d);
    display: flex;
    justify-content: center;
    align-items: center;
    position: relative;
}

.artwork img {
    width: 100%;
    height: 100%;
    object-fit: contain;
    padding: 12px;
}

.placeholder {
    font-size: 55px;
}

.card-info {
    padding: 14px;
}

.station-name {
    font-size: 16px;
    font-weight: bold;
    margin-bottom: 8px;
    min-height: 38px;
    overflow-wrap: anywhere;
}

.details {
    font-size: 12px;
    color: #aaa;
    line-height: 1.7;
    min-height: 38px;
}

.play {
    width: 100%;
    margin-top: 12px;
}

.more {
    display: flex;
    gap: 8px;
    margin-top: 9px;
}

.more a {
    color: #c18bea;
    font-size: 12px;
    text-decoration: none;
}

.active {
    border: 1px solid #b45bff;
}

.player {
    position: fixed;
    bottom: 0;
    left: 0;
    width: 100%;
    background: #202027;
    border-top: 1px solid #555;
    padding: 14px 4%;
    display: flex;
    align-items: center;
    gap: 18px;
    z-index: 10;
}

.player-info {
    min-width: 150px;
    flex: 1;
    overflow: hidden;
}

#nowPlaying {
    font-weight: bold;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

#status {
    color: #aaa;
    font-size: 12px;
    margin-top: 5px;
}

audio {
    max-width: 480px;
    width: 45%;
}

@media(max-width: 600px) {
    .player {
        flex-wrap: wrap;
        gap: 8px;
    }

    audio {
        width: 100%;
        max-width: none;
    }

    .player-info {
        width: 100%;
    }
}
</style>
</head>

<body>

<header>
    <h1>🎧 RAP RADIO WORLDWIDE</h1>
    <p>Discover rap, hip-hop, trap, grime and underground radio stations worldwide.</p>
</header>

<div class="container">

    <div class="toolbar">
        <input
            id="search"
            placeholder="Search stations, countries or genres..."
            oninput="filterStations()"
        >

        <select id="genre" onchange="filterStations()">
            <option value="">All genres</option>
            <option value="rap">Rap</option>
            <option value="hip">Hip-Hop</option>
            <option value="trap">Trap</option>
            <option value="grime">Grime</option>
            <option value="urban">Urban</option>
            <option value="rnb">R&B</option>
            <option value="underground">Underground</option>
        </select>

        <select id="sort" onchange="filterStations()">
            <option value="votes">Most popular</option>
            <option value="name">Name A-Z</option>
            <option value="bitrate">Highest bitrate</option>
            <option value="country">Country</option>
        </select>

        <button onclick="refreshStations()">↻ Refresh</button>
    </div>

    <div class="stats" id="count">
        Loading stations...
    </div>

    <div class="grid" id="grid"></div>

</div>

<div class="player">
    <div class="player-info">
        <div id="nowPlaying">Nothing playing</div>
        <div id="status">Choose a radio station</div>
    </div>

    <audio id="audio" controls></audio>
</div>

<script>

let stations = {{ stations | tojson }};
let currentId = null;

const grid = document.getElementById("grid");
const audio = document.getElementById("audio");


function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, c => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[c]);
}


function render(data) {

    grid.innerHTML = "";

    document.getElementById("count").textContent =
        data.length + " radio stations found";

    if (!data.length) {
        grid.innerHTML =
            "<p>No stations found. Try another search.</p>";
        return;
    }

    data.forEach(s => {

        const card = document.createElement("div");

        card.className =
            "station" + (s.id === currentId ? " active" : "");

        const image = s.favicon
            ? `<img src="${escapeHTML(s.favicon)}"
                    alt=""
                    onerror="this.style.display='none';
                    this.nextElementSibling.style.display='block'">`
            : "";

        card.innerHTML = `
            <div class="artwork">
                ${image}
                <div class="placeholder"
                     style="${s.favicon ? 'display:none' : ''}">
                    🎵
                </div>
            </div>

            <div class="card-info">

                <div class="station-name">
                    ${escapeHTML(s.name)}
                </div>

                <div class="details">
                    🌍 ${escapeHTML(s.country)}<br>
                    ${escapeHTML(s.codec || "Audio")} 
                    ${s.bitrate ? " • " + s.bitrate + " kbps" : ""}
                    <br>
                    ${escapeHTML(s.tags)}
                </div>

                <button class="play"
                    onclick="playStation('${escapeHTML(s.id)}')">
                    ▶ Play station
                </button>

                <div class="more">
                    <a href="${escapeHTML(s.homepage)}"
                       target="_blank" rel="noopener">
                       Website ↗
                    </a>
                </div>

            </div>
        `;

        grid.appendChild(card);
    });
}


function filterStations() {

    const search = document
        .getElementById("search")
        .value.toLowerCase();

    const genre = document
        .getElementById("genre")
        .value.toLowerCase();

    const sort = document.getElementById("sort").value;

    let data = stations.filter(s => {

        const text = [
            s.name,
            s.country,
            s.tags
        ].join(" ").toLowerCase();

        return text.includes(search) &&
            (!genre || s.tags.toLowerCase().includes(genre));
    });

    data.sort((a, b) => {
        if (sort === "name")
            return a.name.localeCompare(b.name);

        if (sort === "bitrate")
            return b.bitrate - a.bitrate;

        if (sort === "country")
            return a.country.localeCompare(b.country);

        return b.votes - a.votes;
    });

    render(data);
}


function playStation(id) {

    const station = stations.find(s => s.id === id);

    if (!station) return;

    currentId = id;

    audio.src = station.stream;
    audio.load();

    audio.play().then(() => {
        document.getElementById("nowPlaying").textContent =
            station.name;

        document.getElementById("status").textContent =
            "▶ Playing • " + station.country;

        filterStations();

    }).catch(error => {

        document.getElementById("status").textContent =
            "Unable to play this stream. Try another station.";

        console.log(error);
    });
}


audio.addEventListener("playing", () => {
    document.getElementById("status").textContent =
        "▶ Stream connected";
});

audio.addEventListener("error", () => {
    document.getElementById("status").textContent =
        "Stream error or unsupported audio format";
});


async function refreshStations() {

    document.getElementById("count").textContent =
        "Discovering stations...";

    try {
        const response = await fetch("/refresh");
        const data = await response.json();

        stations = data.stations;
        filterStations();

    } catch (error) {
        document.getElementById("count").textContent =
            "Could not refresh stations.";
    }
}


render(stations);

</script>
</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(
        PAGE,
        stations=stations_cache
    )


@app.route("/refresh")
def refresh():
    global stations_cache

    stations_cache = discover_stations()

    return jsonify({
        "stations": stations_cache
    })


def initial_scan():
    global stations_cache
    stations_cache = discover_stations()
    print(f"Found {len(stations_cache)} stations.")


if __name__ == "__main__":

    print("=" * 50)
    print("       RAP RADIO WORLDWIDE")
    print("=" * 50)

    initial_scan()

    def open_browser():
        time.sleep(1.5)
        webbrowser.open("http://127.0.0.1:5000")

    threading.Thread(
        target=open_browser,
        daemon=True
    ).start()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
