# World Vision Football Toss Tracker

A local, offline application for tracking successful football throws during activation events. Displays running totals and calculates donation amounts.

## Features

- ✅ **Runs completely offline** - No internet connection required
- ✅ **"NICE THROW!" animation** - Celebratory message appears when a throw is registered
- ✅ **Persistent totals** - Running totals saved to disk and persist across sessions
- ✅ **Configurable donation amount** - Set donation per throw in `config.json`
- ✅ **Visual scoreboard** - Large, easy-to-read display of throws and total donation
- ✅ **Fullscreen support** - Toggle fullscreen mode with F11 for large displays

## Setup Instructions

### Running from Python Source

1. **Install Python Dependencies**
   - Make sure you have Python 3.7+ installed
   - Install dependencies:
     ```bash
     pip install -r requirements.txt
     ```

2. **Configure the Event (Optional)**
   - Edit `config.json` to customize:
     - `donation_per_throw`: The dollar amount donated per successful throw (default: 10)
     - `event_title`: The title displayed at the top of the screen

3. **Run the Application**
   ```bash
   python main.py
   ```

### Running on Windows (Executable)

**For Windows users who don't have Python installed:**

1. Build the executable on a Windows machine:
   - See `BUILD_INSTRUCTIONS.md` for detailed steps
   - Or simply run `build.bat` after installing Python and PyInstaller
   
2. The executable `WorldVisionTossTracker.exe` will be in the `dist` folder
   
3. Copy the `.exe` file to any Windows PC and double-click to run
   - No Python installation needed!
   - `config.json` and `state.json` will be created automatically on first run

## Usage

- **T or 1** - Record Top target (+$10 by default)
- **M or 2** - Record Middle target (+$5 by default)
- **B or 3** - Record Bottom target (+$5 by default)
- **U** - Undo last throw
- **H** - Toggle help overlay
- **F11** - Toggle fullscreen mode
- **Q or ESC** - Exit the application

## Files

- `main.py` - Main application code
- `config.json` - Configuration (donation amount, event title)
- `state.json` - Persistent state (running total of throws)
- `assets/logo.png` - World Vision logo (required)

## Notes

- The program saves state automatically after each throw
- All data is stored locally in JSON files
- The application window starts at 1920x1080 pixels (scales in fullscreen)
- Logo should be placed in `assets/logo.png`
- UI automatically scales when entering/exiting fullscreen mode
- Window is resizable for flexibility on macOS

