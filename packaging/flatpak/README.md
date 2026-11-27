# Flatpak packaging notes

The first working source build does not yet include a verified Flatpak manifest. For public distribution, create and test a manifest with:

- Application ID: `io.github.YOURNAME.RapRadioWorldwide` (replace YOURNAME with the publisher's chosen ID)
- Runtime: a currently supported Freedesktop Platform / SDK branch
- Python, PySide6, requests and Qt Multimedia dependencies
- Network access permission for Radio Browser API and station streams
- A desktop entry and application icon

Do not publish until playback, tray behaviour, notifications and required Qt multimedia plugins have been tested in the sandbox. Flatpak sandbox permissions and desktop portal support should be validated on KDE Plasma.
