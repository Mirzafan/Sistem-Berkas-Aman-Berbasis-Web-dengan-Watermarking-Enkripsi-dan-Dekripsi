# Poppler Setup Guide for Windows

## What is Poppler?
Poppler is a PDF rendering library required by `pdf2image` to convert PDF files to images. It needs to be installed separately from Python packages.

## Installation Steps

### Option 1: Download Pre-built Binaries (Recommended)

1. **Download Poppler for Windows:**
   - Visit: https://github.com/oschwartz10612/poppler-windows/releases/
   - Download the latest release (e.g., `Release-XX.XX.X-X.zip`)

2. **Extract the Archive:**
   - Extract the ZIP file to a location like `C:\poppler`
   - The structure should be: `C:\poppler\Library\bin\` containing `pdftoppm.exe` and other executables

3. **Add to PATH (Method A - System PATH):**
   - Press `Win + X` and select "System"
   - Click "Advanced system settings"
   - Click "Environment Variables"
   - Under "System variables", find and select "Path", then click "Edit"
   - Click "New" and add: `C:\poppler\Library\bin`
   - Click "OK" on all dialogs
   - **Restart your terminal/IDE** for changes to take effect

4. **OR Set Environment Variable (Method B - POPPLER_PATH):**
   - Open PowerShell or Command Prompt
   - Run: `setx POPPLER_PATH "C:\poppler\Library\bin"`
   - **Restart your terminal/IDE** for changes to take effect

### Option 2: Using Conda (If you have Anaconda/Miniconda)

```bash
conda install -c conda-forge poppler
```

### Option 3: Using Chocolatey (If you have Chocolatey installed)

```bash
choco install poppler
```

## Verify Installation

After installation, verify Poppler is accessible:

```bash
pdftoppm -v
```

Or in Python:
```python
from pdf2image import convert_from_path
pages = convert_from_path("test.pdf", dpi=200)
print("Poppler is working!")
```

## Troubleshooting

- **"Unable to get page count"**: Poppler is not in PATH or POPPLER_PATH is not set correctly
- **"pdftoppm is not recognized"**: Restart your terminal/IDE after adding to PATH
- **Path issues**: Make sure the path points to the `bin` folder containing `pdftoppm.exe`

## Quick Test

After installation, restart your Flask application and try uploading a PDF file for watermarking.

