from PySide6.QtCore import QObject, Signal, QUrl
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer, QMediaMetaData


class AudioEngine(QObject):
    state_changed = Signal(str)
    error_changed = Signal(str)
    metadata_changed = Signal(str, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.output = QAudioOutput(self)
        self.player = QMediaPlayer(self)
        self.player.setAudioOutput(self.output)
        self.player.playbackStateChanged.connect(self._state)
        self.player.errorOccurred.connect(self._error)
        self.player.metaDataChanged.connect(self._metadata)

    def play(self, url):
        self.error_changed.emit("")
        self.player.setSource(url)
        self.player.play()

    def pause(self):
        self.player.pause()

    def stop(self):
        self.player.stop()
        self.player.setSource(QUrl())

    def toggle(self):
        if self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self.pause()
        else:
            self.player.play()

    def set_volume(self, value):
        self.output.setVolume(max(0, min(100, value)) / 100.0)

    def _state(self, state):
        mapping = {
            QMediaPlayer.PlaybackState.PlayingState: "Playing",
            QMediaPlayer.PlaybackState.PausedState: "Paused",
            QMediaPlayer.PlaybackState.StoppedState: "Stopped",
        }
        self.state_changed.emit(mapping.get(state, "Stopped"))

    def _error(self, error, message):
        if error != QMediaPlayer.Error.NoError:
            self.error_changed.emit(message or "The stream could not be played.")

    def _metadata(self):
        metadata = self.player.metaData()
        title = metadata.stringValue(QMediaMetaData.Key.Title)
        artist = metadata.stringValue(QMediaMetaData.Key.ContributingArtist)
        if not artist:
            artist = metadata.stringValue(QMediaMetaData.Key.AlbumArtist)
        if title or artist:
            self.metadata_changed.emit(title, artist)
