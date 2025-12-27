# Quick Setup Guide - Fix Poppler Error

## The Problem
You're seeing: `PDFInfoNotInstalledError: Unable to get page count. Is poppler installed and in PATH?`

## Quick Solution (Choose One)

### Option 1: Set POPPLER_PATH Environment Variable (Easiest)

1. **Download Poppler:**
   - Go to: https://github.com/oschwartz10612/poppler-windows/releases/
   - Download the latest ZIP file (e.g., `Release-23.11.0-0.zip`)

2. **Extract it:**
   - Extract to `C:\poppler` (or any location you prefer)
   - You should have: `C:\poppler\Library\bin\pdftoppm.exe`

3. **Set Environment Variable:**
   - Open PowerShell as Administrator
   - Run: `setx POPPLER_PATH "C:\poppler\Library\bin"`
   - **Restart your IDE/terminal** (important!)

4. **Verify:**
   ```powershell
   python check_poppler.py
   ```

### Option 2: Use Installation Script

Run the automated installer:
```powershell
.\install_poppler.ps1
```

### Option 3: Manual Path in Code (Temporary)

If you've downloaded Poppler but don't want to set environment variables, you can edit `watermark.py`:

Find line 13-14 and change:
```python
POPPLER_PATH = None
```

To:
```python
POPPLER_PATH = r"C:\poppler\Library\bin"  # Change to your actual path
```

### Option 4: Add to System PATH

1. Download and extract Poppler to `C:\poppler`
2. Press `Win + X` → System → Advanced system settings
3. Click "Environment Variables"
4. Under "System variables", select "Path" → "Edit"
5. Click "New" → Add: `C:\poppler\Library\bin`
6. Click OK on all dialogs
7. **Restart your IDE/terminal**

## After Installation

Restart your Flask application and try uploading a PDF file again.

## Need Help?

Run the diagnostic script:
```powershell
python check_poppler.py
```

This will tell you exactly what's missing and where to find Poppler if it's already installed.

