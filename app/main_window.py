from PySide6.QtCore import Qt, QThread, QUrl, QTimer
from PySide6.QtGui import QAction, QIcon, QPixmap
from PySide6.QtWidgets import QStyle, QDialog, QDialogButtonBox
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QComboBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QFrame, QSlider, QSizePolicy, QSystemTrayIcon, QMenu, QAbstractItemView, QStatusBar)
from app.theme import LIGHT_STYLESHEET
from player.audio_engine import AudioEngine
from stations.discovery import DiscoveryWorker
from pathlib import Path


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Rap Radio Worldwide")
        self.asset_dir = Path(__file__).resolve().parent.parent / "assets"
        self.app_icon = QIcon(str(self.asset_dir / "rap-radio-worldwide-icon.png"))
        self.setWindowIcon(self.app_icon)
        self.resize(1180, 790)
        self.setMinimumSize(850, 620)
        self.setStyleSheet(LIGHT_STYLESHEET)
        self.audio = AudioEngine(self)
        self.stations = []
        self.visible_stations = []
        self.current_station = None
        self.discovery_thread = None
        self.discovery_worker = None
        self._filter_timer = QTimer(self)
        self._filter_timer.setSingleShot(True)
        self._filter_timer.setInterval(250)
        self._filter_timer.timeout.connect(self._render_stations)
        self._build_ui()
        self._build_tray()
        self.audio.state_changed.connect(self._playback_state)
        self.audio.error_changed.connect(self._playback_error)
        self.audio.metadata_changed.connect(self._metadata)
        self.refresh_stations()

    def _build_ui(self):
        root = QWidget()
        layout = QVBoxLayout(root)
        layout.setContentsMargins(28, 22, 28, 18)
        layout.setSpacing(15)

        header = QHBoxLayout()
        logo = QLabel()
        logo.setObjectName("brandLogo")
        logo.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        logo.setMinimumHeight(112)
        logo.setMaximumHeight(150)
        logo.setMinimumWidth(360)
        logo.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        logo_pixmap = QPixmap(str(self.asset_dir / "rap-radio-worldwide-banner.png"))
        logo.setPixmap(logo_pixmap.scaled(
            820, 142, Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation))
        logo.setToolTip("Rap Radio Worldwide")
        header.addWidget(logo, 1)
        self.refresh_button = QPushButton("↻  Refresh stations")
        self.refresh_button.setObjectName("primaryButton")
        self.refresh_button.clicked.connect(self.refresh_stations)
        header.addWidget(self.refresh_button)
        self.about_button = QPushButton("ⓘ  About")
        self.about_button.clicked.connect(self.show_about)
        header.addWidget(self.about_button)
        layout.addLayout(header)

        toolbar = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search stations, countries or genres…")
        self.search.textChanged.connect(self._schedule_render)
        self.genre = QComboBox()
        self.genre.addItems(["All genres", "Rap", "Hip-Hop", "Trap", "Grime", "Urban", "R&B", "Underground"])
        self.genre.currentIndexChanged.connect(self._schedule_render)
        self.sort = QComboBox()
        self.sort.addItem("Most popular", "votes")
        self.sort.addItem("Name A–Z", "name")
        self.sort.addItem("Highest bitrate", "bitrate")
        self.sort.addItem("Country", "country")
        self.sort.currentIndexChanged.connect(self._schedule_render)
        toolbar.addWidget(self.search, 1)
        toolbar.addWidget(self.genre)
        toolbar.addWidget(self.sort)
        layout.addLayout(toolbar)

        self.count_label = QLabel("Preparing station discovery…")
        self.count_label.setObjectName("subtitle")
        layout.addWidget(self.count_label)
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["Station", "Country", "Genre / tags", "Format", "Bitrate"])
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        # Fixed widths avoid repeatedly measuring thousands of cells while filtering.
        for col in (1, 2, 3, 4):
            self.table.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeMode.Interactive)
        self.table.setColumnWidth(1, 125)
        self.table.setColumnWidth(2, 260)
        self.table.setColumnWidth(3, 85)
        self.table.setColumnWidth(4, 85)
        self.table.cellClicked.connect(self.play_selected)
        layout.addWidget(self.table, 1)

        player_panel = QFrame()
        player_panel.setObjectName("panel")
        player_layout = QHBoxLayout(player_panel)
        player_layout.setContentsMargins(18, 14, 18, 14)
        now_col = QVBoxLayout()
        self.now_title = QLabel("Nothing playing")
        self.now_title.setStyleSheet("font-size: 12pt; font-weight: 750;")
        self.now_subtitle = QLabel("Select a station to start listening")
        self.now_subtitle.setObjectName("subtitle")
        now_col.addWidget(self.now_title)
        now_col.addWidget(self.now_subtitle)
        player_layout.addLayout(now_col, 1)
        self.play_button = QPushButton("▶  Play")
        self.play_button.setObjectName("playButton")
        self.play_button.clicked.connect(self.toggle_playback)
        self.stop_button = QPushButton("■  Stop")
        self.stop_button.clicked.connect(self.stop_playback)
        player_layout.addWidget(self.play_button)
        player_layout.addWidget(self.stop_button)
        player_layout.addWidget(QLabel("Volume"))
        self.volume = QSlider(Qt.Orientation.Horizontal)
        self.volume.setRange(0, 100)
        self.volume.setValue(70)
        self.volume.setFixedWidth(115)
        self.volume.valueChanged.connect(self.audio.set_volume)
        self.audio.set_volume(70)
        player_layout.addWidget(self.volume)
        layout.addWidget(player_panel)

        self.setCentralWidget(root)
        self.setStatusBar(QStatusBar())
        self.statusBar().showMessage("Ready")

    def show_about(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("About Rap Radio Worldwide")
        dialog.setWindowIcon(self.app_icon)
        dialog.setFixedSize(460, 520)
        dialog.setStyleSheet("""
            QDialog {
                background-color: #171322;
                color: #f5efff;
            }
            QLabel {
                color: #f5efff;
            }
            QPushButton {
                background-color: #7838c8;
                color: white;
                border: none;
                border-radius: 7px;
                padding: 9px 24px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #9254e0;
            }
        """)

        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(14)

        logo = QLabel()
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pixmap = QPixmap(str(self.asset_dir / "rap-radio-worldwide-banner.png"))
        if not pixmap.isNull():
            logo.setPixmap(pixmap.scaled(
                390, 125,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            ))
        layout.addWidget(logo)

        heading = QLabel("About Rap Radio Worldwide")
        heading.setAlignment(Qt.AlignmentFlag.AlignCenter)
        heading.setStyleSheet("font-size: 19pt; font-weight: bold; color: #c49aff;")
        layout.addWidget(heading)

        description = QLabel(
            "Bringing rap and hip-hop radio stations from around the world together."
        )
        description.setAlignment(Qt.AlignmentFlag.AlignCenter)
        description.setWordWrap(True)
        layout.addWidget(description)

        features = QLabel(
            "• Worldwide rap and hip-hop stations\n"
            "• Live radio streaming\n"
            "• Station search and genre filters\n"
            "• Volume control and system tray access"
        )
        features.setAlignment(Qt.AlignmentFlag.AlignLeft)
        features.setStyleSheet("font-size: 10pt; line-height: 1.5;")
        layout.addWidget(features)

        version = QLabel("Version 1.2")
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version.setStyleSheet("font-weight: bold; color: #c49aff;")
        layout.addWidget(version)

        creator = QLabel(
            "Created by Mark Griffiths\n"
            "Contact: rapradioworldwide@gmail.com"
        )
        creator.setAlignment(Qt.AlignmentFlag.AlignCenter)
        creator.setWordWrap(True)
        layout.addWidget(creator)

        slogan = QLabel("One World. One Sound. All Rap.")
        slogan.setAlignment(Qt.AlignmentFlag.AlignCenter)
        slogan.setStyleSheet(
            "font-size: 12pt; font-weight: bold; color: #c49aff;"
        )
        layout.addWidget(slogan)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(dialog.reject)
        buttons.accepted.connect(dialog.accept)
        layout.addWidget(buttons)

        dialog.exec()

    def _build_tray(self):
        self.tray = QSystemTrayIcon(self)
        self.tray.setIcon(self.app_icon)
        self.tray.setToolTip("Rap Radio Worldwide")
        menu = QMenu()
        show_action = QAction("Show Rap Radio Worldwide", self)
        show_action.triggered.connect(self.showNormal)
        play_action = QAction("Play / Pause", self)
        play_action.triggered.connect(self.toggle_playback)
        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(self.quit_app)
        menu.addAction(show_action)
        menu.addAction(play_action)
        menu.addSeparator()
        about_action = QAction("About Rap Radio Worldwide", self)
        about_action.triggered.connect(self.show_about)
        menu.addAction(about_action)
        menu.addSeparator()
        menu.addAction(quit_action)
        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self._tray_activated)
        if QSystemTrayIcon.isSystemTrayAvailable():
            self.tray.show()

    def _tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.showNormal()
            self.raise_()
            self.activateWindow()

    def refresh_stations(self):
        if self.discovery_thread and self.discovery_thread.isRunning():
            return
        self.refresh_button.setEnabled(False)
        self.count_label.setText("Discovering English-language stations in the background…")
        self.statusBar().showMessage("Contacting Radio Browser…")
        self.discovery_thread = QThread(self)
        self.discovery_worker = DiscoveryWorker()
        self.discovery_worker.moveToThread(self.discovery_thread)
        self.discovery_thread.started.connect(self.discovery_worker.run)
        self.discovery_worker.progress.connect(self.count_label.setText)
        self.discovery_worker.finished.connect(self._discovery_finished)
        self.discovery_worker.failed.connect(self._discovery_failed)
        self.discovery_worker.finished.connect(self.discovery_thread.quit)
        self.discovery_worker.failed.connect(self.discovery_thread.quit)
        self.discovery_thread.finished.connect(self.discovery_worker.deleteLater)
        self.discovery_thread.finished.connect(self._thread_finished)
        self.discovery_thread.finished.connect(self.discovery_thread.deleteLater)
        self.discovery_thread.start()

    def _thread_finished(self):
        self.discovery_thread = None
        self.discovery_worker = None

    def _discovery_finished(self, stations):
        failed_keys = getattr(self, "_failed_station_keys", set())

        self.stations = [
            station for station in stations
            if (station.get("id") or station.get("stream")) not in failed_keys
        ]

        self._render_stations()
        self.refresh_button.setEnabled(True)

        self.statusBar().showMessage(
            f"Found {len(self.stations):,} working English-language stations",
            7000
        )

    def _discovery_failed(self, message):
        self.refresh_button.setEnabled(True)
        self.count_label.setText("Station discovery failed. Try Refresh stations again.")
        self.statusBar().showMessage("Discovery error: " + message, 12000)
        self._render_stations()

    def _schedule_render(self, *_):
        # Debounce typing and rapid filter changes so the table is only rebuilt
        # after the user pauses briefly.
        self._filter_timer.start()

    def _render_stations(self, *_):
        query = self.search.text().strip().casefold()
        genre = self.genre.currentText().casefold()
        data = self.stations

        if genre != "all genres":
            needle = "rnb" if genre == "r&b" else genre
            data = [s for s in data if needle in str(s.get("tags") or "").casefold()]

        if query:
            data = [s for s in data if query in (
                str(s.get("name") or "") + " " +
                str(s.get("country") or "") + " " +
                str(s.get("tags") or "")
            ).casefold()]

        sort_key = self.sort.currentData()
        if sort_key == "name":
            data.sort(key=lambda s: str(s.get("name") or "").casefold())
        elif sort_key == "bitrate":
            data.sort(key=lambda s: int(s.get("bitrate") or 0), reverse=True)
        elif sort_key == "country":
            data.sort(key=lambda s: str(s.get("country") or "").casefold())
        else:
            data.sort(key=lambda s: int(s.get("votes") or 0), reverse=True)

        # Keep filtering across the full result set, but only create visible
        # table cells for the first 500 matches. This avoids thousands of
        # QWidget table items being created on the GUI thread.
        total_matches = len(data)
        display_data = data[:500]
        self.visible_stations = display_data

        self.table.setUpdatesEnabled(False)
        try:
            self.table.clearContents()
            self.table.setRowCount(len(display_data))
            for row, station in enumerate(display_data):
                values = [
                    station.get("name", "Unknown station"),
                    station.get("country", "Unknown"),
                    station.get("tags", ""),
                    station.get("codec", "Audio"),
                    f"{station.get('bitrate', 0)} kbps" if station.get("bitrate") else "—"
                ]
                for col, value in enumerate(values):
                    self.table.setItem(row, col, QTableWidgetItem(str(value)))
        finally:
            self.table.setUpdatesEnabled(True)
            self.table.viewport().update()

        if total_matches > len(display_data):
            self.count_label.setText(
                f"Showing {len(display_data):,} of {total_matches:,} matching stations"
                "  •  Add a search term to narrow results")
        else:
            self.count_label.setText(
                f"{total_matches:,} stations shown  •  English-language discovery"
                "  •  Select a station to play")

    def _selected_station(self):
        row = self.table.currentRow()
        if row < 0 or row >= len(self.visible_stations):
            return None
        return self.visible_stations[row]

    def play_selected(self, *_):
        station = self._selected_station()
        if station:
            self.current_station = station
            self.audio.play(QUrl(station["stream"]))
            self.now_title.setText(station.get("name", "Unknown station"))
            self.now_subtitle.setText(f"{station.get('country', 'Unknown')}  •  Connecting…")
            self.play_button.setText("Ⅱ  Pause")
            self.statusBar().showMessage("Connecting to " + station.get("name", "station"))

    def toggle_playback(self):
        if self.current_station is None:
            self.play_selected()
        else:
            self.audio.toggle()

    def stop_playback(self):
        self.audio.stop()
        self.current_station = None
        self.now_title.setText("Nothing playing")
        self.now_subtitle.setText("Select a station to start listening")
        self.play_button.setText("▶  Play")

    def _playback_state(self, state):
        self.play_button.setText("Ⅱ  Pause" if state == "Playing" else "▶  Play")
        if state == "Playing" and self.current_station:
            self.now_subtitle.setText(f"{self.current_station.get('country', 'Unknown')}  •  Live stream")

    def _playback_error(self, message):
        if not message:
            return

        station = self.current_station

        if station:
            station_name = station.get("name", "Unknown station")
            station_key = station.get("id") or station.get("stream")

            if not hasattr(self, "_failed_station_keys"):
                self._failed_station_keys = set()

            if station_key:
                self._failed_station_keys.add(station_key)

            # Remove the failed station from the current results.
            self.stations = [
                item for item in self.stations
                if (item.get("id") or item.get("stream")) != station_key
            ]

            self.current_station = None
            self.audio.stop()
            self._render_stations()

            self.now_title.setText("Station removed")
            self.now_subtitle.setText(
                "This station failed to play and has been removed for this session."
            )
            self.play_button.setText("▶  Play")

            self.statusBar().showMessage(
                f"Removed {station_name} after a playback error: {message}",
                12000
            )

            self._notify(
                "Station removed",
                f"{station_name} was removed because playback failed."
            )
        else:
            self.now_subtitle.setText("Playback error: " + message)
            self.statusBar().showMessage("Playback error: " + message, 12000)

    def _metadata(self, title, artist):
        if title or artist:
            track = " — ".join(part for part in (artist, title) if part)
            self.now_subtitle.setText(track)
            self._notify("Now playing", track)

    def _notify(self, title, message):
        if self.tray and self.tray.isVisible() and not self.isActiveWindow():
            self.tray.showMessage(title, message, QSystemTrayIcon.MessageIcon.Information, 4500)

    def closeEvent(self, event):
        if QSystemTrayIcon.isSystemTrayAvailable() and self.tray.isVisible():
            event.ignore()
            self.hide()
            self.tray.showMessage("Rap Radio Worldwide", "Still running in the system tray.",
                                  QSystemTrayIcon.MessageIcon.Information, 2500)
        else:
            self.quit_app()
            event.accept()

    def quit_app(self):
        self.audio.stop()
        if self.tray:
            self.tray.hide()
        from PySide6.QtWidgets import QApplication
        QApplication.quit()
