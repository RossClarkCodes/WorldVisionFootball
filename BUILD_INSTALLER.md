## Build a Standard Windows Installer (Setup.exe)

This produces a normal Windows installer that:
- Installs the app for the current user under `%LOCALAPPDATA%\WorldVisionTossTracker`
- Creates a Desktop shortcut and a Start Menu entry
- Optionally launches the app after install

### Prerequisites (on a Windows machine)
- Python 3.11+ installed and on PATH
- Run in project root and install dependencies:
  - `pip install -r requirements.txt`
- Install Inno Setup 6:
  - Download from https://jrsoftware.org/isinfo.php

### Option A — One-command build
Run:

```bat
make_installer.bat
```

This will:
1) Build the one-folder app via PyInstaller into `dist/WorldVisionTossTracker/`
2) Build `WorldVisionTossTracker_Setup.exe` using Inno Setup

### Option B — Manual steps
1) Build the app:

```bat
pyinstaller --noconfirm --name "WorldVisionTossTracker" --windowed --add-data "assets;assets" main.py
```

2) Build the installer:

```bat
"C:\\Program Files (x86)\\Inno Setup 6\\ISCC.exe" installer.iss
```

The output `WorldVisionTossTracker_Setup.exe` will be in the project root.

### Installing on another Windows PC
1) Copy `WorldVisionTossTracker_Setup.exe` to the PC
2) Run it and follow the wizard
3) A Desktop shortcut and Start Menu entry will be created automatically

### Notes
- The installer installs to `%LOCALAPPDATA%` so the app can write `state.json` next to the executable without admin permissions.
- If you prefer installing to Program Files, update the app to store data under `%LOCALAPPDATA%\WorldVisionTossTracker` (I can make that change on request) and change `DefaultDirName` in `installer.iss` to `{pf}\World Vision Toss Tracker`.


