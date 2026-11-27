from PySide6.QtWidgets import (QDialog, QDialogButtonBox, QFormLayout, QLineEdit,
                               QMessageBox, QVBoxLayout)


class StationDialog(QDialog):
    def __init__(self, parent=None, station=None):
        super().__init__(parent)
        self.setWindowTitle("Add station" if station is None else "Edit station")
        self.setMinimumWidth(430)
        self.name = QLineEdit((station or {}).get("name", ""))
        self.stream = QLineEdit((station or {}).get("stream", ""))
        self.country = QLineEdit((station or {}).get("country", ""))
        self.tags = QLineEdit((station or {}).get("tags", ""))
        self.homepage = QLineEdit((station or {}).get("homepage", ""))
        form = QFormLayout()
        form.addRow("Station name", self.name)
        form.addRow("Stream URL", self.stream)
        form.addRow("Country", self.country)
        form.addRow("Genres / tags", self.tags)
        form.addRow("Website", self.homepage)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self._accept)
        buttons.rejected.connect(self.reject)
        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

    def _accept(self):
        if not self.name.text().strip() or not self.stream.text().strip():
            QMessageBox.warning(self, "Missing information", "A station name and stream URL are required.")
            return
        if not self.stream.text().strip().lower().startswith(("http://", "https://")):
            QMessageBox.warning(self, "Invalid stream URL", "The stream URL must start with http:// or https://.")
            return
        self.accept()

    def station(self):
        return {"id": "custom-" + __import__("uuid").uuid4().hex,
                "name": self.name.text().strip(), "stream": self.stream.text().strip(),
                "country": self.country.text().strip() or "Unknown", "tags": self.tags.text().strip(),
                "homepage": self.homepage.text().strip(), "favicon": "", "bitrate": 0,
                "codec": "", "votes": 0, "is_favorite": 0, "is_custom": 1}
