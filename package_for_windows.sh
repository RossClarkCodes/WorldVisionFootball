#!/bin/bash
# Script to package the project for sending to Windows colleague
# Creates a clean zip file with only necessary files

echo "Packaging World Vision Toss Tracker for Windows..."
echo ""

# Create a temporary directory for packaging
PACKAGE_DIR="WorldVisionTossTracker_Windows"
ZIP_FILE="WorldVisionTossTracker_Windows.zip"

# Remove old package if it exists
rm -rf "$PACKAGE_DIR"
rm -f "$ZIP_FILE"

# Create package directory
mkdir -p "$PACKAGE_DIR"

# Copy necessary files
echo "Copying files..."
cp main.py "$PACKAGE_DIR/"
cp config.json "$PACKAGE_DIR/"
cp requirements.txt "$PACKAGE_DIR/"
cp build.bat "$PACKAGE_DIR/"
cp build_exe.py "$PACKAGE_DIR/"
cp WorldVisionTossTracker.spec "$PACKAGE_DIR/"

# Copy documentation
cp README.md "$PACKAGE_DIR/"
cp BUILD_INSTRUCTIONS.md "$PACKAGE_DIR/"
cp QUICK_BUILD.md "$PACKAGE_DIR/"
cp PACKAGE_FOR_WINDOWS.md "$PACKAGE_DIR/"

# Copy assets folder
cp -r assets "$PACKAGE_DIR/"

# Create zip file
echo "Creating zip file..."
zip -r "$ZIP_FILE" "$PACKAGE_DIR" -x "*.DS_Store" "__MACOSX/*"

# Clean up
rm -rf "$PACKAGE_DIR"

echo ""
echo "✅ Package created: $ZIP_FILE"
echo ""
echo "File size:"
ls -lh "$ZIP_FILE" | awk '{print $5}'
echo ""
echo "Ready to send to your colleague!"
echo ""
echo "Send via:"
echo "  - Email (if small enough)"
echo "  - Google Drive / Dropbox / OneDrive"
echo "  - WeTransfer / SendAnywhere"
echo "  - USB drive"

