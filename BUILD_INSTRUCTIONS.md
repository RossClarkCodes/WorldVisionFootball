# Building Windows Executable

This guide explains how to create a Windows `.exe` file from this Python application.

## Option 1: Build on Windows Machine (Recommended)

### Prerequisites
1. Install Python 3.7+ on Windows (download from python.org)
2. Open Command Prompt or PowerShell
3. Navigate to the project folder
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Build Steps

**Method A: Using the batch file (Easiest)**
```cmd
build.bat
```

**Method B: Using Python build script**
```cmd
python build_exe.py
```

**Method C: Using PyInstaller directly with spec file**
```cmd
pyinstaller WorldVisionTossTracker.spec
```

**Method D: Using command line directly**
```cmd
pyinstaller --name=WorldVisionTossTracker --onefile --windowed --add-data="assets;assets" --add-data="config.json;." --hidden-import=pygame --clean --noconfirm main.py
```

### Output
- The executable will be created in the `dist` folder: `WorldVisionTossTracker.exe`
- You can copy this single `.exe` file to any Windows machine
- First run will automatically create `config.json` and `state.json` if they don't exist

### Distribution
1. Copy `WorldVisionTossTracker.exe` to your Windows machine
2. The `.exe` is self-contained - no Python installation needed!
3. Double-click to run

---

## Option 2: Build Using GitHub Actions (Cross-Platform)

If you don't have access to a Windows machine, you can use GitHub Actions to build it automatically.

### Setup
1. Create a GitHub repository
2. Add this workflow file: `.github/workflows/build-windows.yml`
3. Push the code
4. GitHub Actions will build the `.exe` and make it available as a download

See example workflow in the repository if provided.

---

## Option 3: Use Wine on Mac/Linux (Advanced)

You can try using Wine to run Windows tools on Mac/Linux, but this is less reliable:

```bash
# Install Wine (varies by OS)
# Then try to run PyInstaller through Wine
```

---

## Troubleshooting

### Antivirus Warnings
Some antivirus software may flag PyInstaller executables as suspicious. This is a false positive. You may need to:
- Add an exception for the executable
- Code sign the executable (requires a certificate)

### Missing Assets
If the logo or other assets don't load:
- Ensure the `assets` folder is included in the build
- Check that paths in the code are relative, not absolute

### Large File Size
The `.exe` will be large (20-50MB) because it includes Python and all dependencies. This is normal for PyInstaller.

---

## Notes

- The executable is standalone - no Python installation required on target machine
- `config.json` will be created automatically on first run if missing
- `state.json` will be created automatically on first run if missing
- The executable includes pygame and all other dependencies

