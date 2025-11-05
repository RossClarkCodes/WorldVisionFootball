#!/usr/bin/env python3
"""
Build script to create a Windows executable using PyInstaller.
Run this script on a Windows machine to create the .exe file.
"""

import PyInstaller.__main__
import os

# Get the directory of this script
script_dir = os.path.dirname(os.path.abspath(__file__))

# PyInstaller arguments
args = [
    'main.py',                           # Main script
    '--name=WorldVisionTossTracker',     # Name of the executable
    '--onefile',                         # Create a single executable file
    '--windowed',                         # No console window (GUI app)
    '--add-data=assets;assets',          # Include assets folder (Windows uses ;)
    '--add-data=assets/Animations;assets/Animations',  # Include Animations folder
    '--add-data=assets/animations;assets/animations',  # Include animations folder (lowercase)
    '--add-data=config.json;.',          # Include config.json
    '--hidden-import=pygame',            # Ensure pygame is included
    '--clean',                            # Clean cache before building
    '--noconfirm',                        # Overwrite output without asking
]

print("Building Windows executable...")
print("This will create a single .exe file in the 'dist' folder")
print()

PyInstaller.__main__.run(args)

print()
print("✅ Build complete!")
print("The executable should be in the 'dist' folder: WorldVisionTossTracker.exe")
print()
print("Note: The .exe will create config.json and state.json automatically if they don't exist.")

