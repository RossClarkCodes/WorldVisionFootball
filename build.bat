@echo off
REM Build script for Windows - creates WorldVisionTossTracker.exe
REM Make sure PyInstaller is installed: pip install pyinstaller

echo Building World Vision Toss Tracker executable...
echo.

pyinstaller --name=WorldVisionTossTracker --onefile --windowed --add-data="assets;assets" --add-data="assets/Animations;assets/Animations" --add-data="assets/animations;assets/animations" --add-data="config.json;." --hidden-import=pygame --clean --noconfirm main.py

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ✅ Build successful!
    echo The executable is in the 'dist' folder: WorldVisionTossTracker.exe
    echo.
    echo You can now copy WorldVisionTossTracker.exe to any Windows PC and run it.
    echo No Python installation required!
) else (
    echo.
    echo ❌ Build failed. Check the error messages above.
)

pause

