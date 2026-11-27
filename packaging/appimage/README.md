# Build the Rap Radio Worldwide AppImage

Run this on Kubuntu 26.04 x86_64 with an internet connection.

1. Install the small set of system build prerequisites:

   ```bash
   sudo apt update
   sudo apt install python3 python3-venv curl fuse3
   ```

2. Open Konsole in the extracted `rap-radio-worldwide` folder and run:

   ```bash
   ./packaging/appimage/build-appimage.sh
   ```

3. When it finishes, the AppImage will be in the project folder:

   `Rap-Radio-Worldwide-x86_64.AppImage`

4. Make it executable and launch it:

   ```bash
   chmod +x Rap-Radio-Worldwide-x86_64.AppImage
   ./Rap-Radio-Worldwide-x86_64.AppImage
   ```

This build script uses PyInstaller to bundle Python, PySide6 and its Qt plugins,
then appimagetool to produce the AppImage. AppImage builds should be tested on
the target Kubuntu system, especially audio playback (Qt Multimedia backend)
and KDE system-tray integration. If playback fails on another distribution,
the Qt Multimedia backend or host multimedia libraries may need additional
bundling for that target.
