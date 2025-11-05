# Packaging Instructions for Windows Colleague

## What to Send

You can send the project in a few ways. Here are the best options:

## Option 1: Zip File (Recommended)

1. **Create a zip file** with these files/folders:
   - `main.py`
   - `config.json`
   - `requirements.txt`
   - `build.bat`
   - `build_exe.py`
   - `WorldVisionTossTracker.spec`
   - `BUILD_INSTRUCTIONS.md`
   - `QUICK_BUILD.md`
   - `README.md`
   - `assets/` folder (with logo.png inside)

2. **Exclude these** (not needed):
   - `__pycache__/` folder
   - `*.pyc` files
   - `state.json` (will be created automatically)
   - `dist/` folder (if exists)
   - `build/` folder (if exists)
   - `test_app.py` (testing file, not needed)

3. **Send via:**
   - Email (if under size limit ~25MB)
   - Google Drive / Dropbox / OneDrive (share link)
   - WeTransfer / SendAnywhere (for larger files)
   - USB drive / external hard drive

## Option 2: Pre-built Executable (If You Can Build It)

If you can build the `.exe` yourself (on Windows or via virtual machine):
1. Build the executable following BUILD_INSTRUCTIONS.md
2. Send ONLY the `WorldVisionTossTracker.exe` file
3. Much simpler - they just double-click to run!

## Option 3: Git Repository (If Using Version Control)

If you use GitHub/GitLab:
1. Push code to repository
2. Share the repository link
3. They can download as zip from the web interface

---

## Quick Checklist Before Sending

✅ All source files included  
✅ `assets/logo.png` included  
✅ `build.bat` included  
✅ `BUILD_INSTRUCTIONS.md` included  
✅ No `__pycache__` or temp files  
✅ `config.json` included (they can edit if needed)  

---

## What Your Colleague Needs to Do

1. Extract the zip file
2. Follow `QUICK_BUILD.md` instructions
3. Run `build.bat` to create the executable
4. Use the `.exe` file in the `dist` folder

---

## File Size Estimates

- Source code package: ~100KB (very small)
- With assets: ~100-200KB (still tiny)
- Built executable: ~20-50MB (large, but standalone)

If email has size limits, use cloud storage instead!

