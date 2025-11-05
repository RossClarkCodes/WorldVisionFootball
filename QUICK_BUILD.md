# Quick Build Guide - Windows Executable

## For Your Coworker (Windows PC)

### Step 1: Get the Files
Copy the entire project folder to a Windows computer.

### Step 2: Install Python (if not already installed)
1. Download Python from https://www.python.org/downloads/
2. During installation, check "Add Python to PATH"
3. Verify installation: Open Command Prompt and type `python --version`

### Step 3: Install PyInstaller
1. Open Command Prompt (cmd)
2. Navigate to the project folder:
   ```cmd
   cd path\to\world_vision_throw_tracker
   ```
3. Install dependencies:
   ```cmd
   pip install -r requirements.txt
   ```

### Step 4: Build the Executable
Simply double-click `build.bat` or run in Command Prompt:
```cmd
build.bat
```

### Step 5: Find Your Executable
- Look in the `dist` folder
- You'll find `WorldVisionTossTracker.exe`
- This single file is all you need!

### Step 6: Distribute
- Copy `WorldVisionTossTracker.exe` to any Windows PC
- Double-click to run - no Python needed!
- The app will create `config.json` and `state.json` automatically

---

## Troubleshooting

**"pyinstaller is not recognized"**
- Make sure Python is in your PATH
- Try: `python -m pip install pyinstaller`
- Then: `python -m PyInstaller --onefile --windowed main.py`

**Antivirus warning**
- Some antivirus software may flag the .exe (false positive)
- You may need to add an exception
- Or build on the target machine

**Missing assets**
- Make sure the `assets` folder is in the project directory
- The build script should include it automatically

---

## Alternative: Pre-built Executable

If your coworker doesn't have Python installed, you can:
1. Build the .exe on your Mac using a virtual Windows machine (Parallels, VMware)
2. Or ask someone with Python on Windows to build it
3. Or use an online build service

---

**Need help?** Check `BUILD_INSTRUCTIONS.md` for more detailed information.

