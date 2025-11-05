@echo off
setlocal ENABLEDELAYEDEXPANSION

REM Build the app with PyInstaller (one-folder)
if not exist .venv goto build
call .venv\Scripts\activate

:build
echo === Building PyInstaller one-folder ===
pyinstaller --noconfirm --name "WorldVisionTossTracker" --windowed --add-data "assets;assets" main.py
if %errorlevel% neq 0 (
  echo PyInstaller build failed.
  exit /b 1
)

REM Locate Inno Setup Compiler (ISCC)
set ISCC="C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
if not exist %ISCC% set ISCC="C:\Program Files\Inno Setup 6\ISCC.exe"
if not exist %ISCC% (
  echo Could not find Inno Setup Compiler (ISCC.exe). Please install Inno Setup 6.
  echo Download: https://jrsoftware.org/isinfo.php
  exit /b 1
)

echo === Building Installer with Inno Setup ===
%ISCC% installer.iss
if %errorlevel% neq 0 (
  echo Inno Setup build failed.
  exit /b 1
)

echo === Done ===
echo Output: WorldVisionTossTracker_Setup.exe
endlocal


