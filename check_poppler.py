"""
Helper script to check Poppler installation and provide setup instructions.
Run this script to verify if Poppler is properly installed.
"""

import os
import sys

def check_poppler():
    """Check if Poppler is installed and accessible."""
    print("Checking Poppler installation...")
    print("-" * 50)
    
    # Check environment variable
    poppler_path = os.environ.get('POPPLER_PATH')
    if poppler_path:
        print(f"✓ POPPLER_PATH environment variable is set: {poppler_path}")
        if os.path.exists(poppler_path):
            pdftoppm = os.path.join(poppler_path, "pdftoppm.exe")
            if os.path.exists(pdftoppm):
                print(f"✓ Poppler binaries found at: {poppler_path}")
                return True
            else:
                print(f"✗ pdftoppm.exe not found in {poppler_path}")
        else:
            print(f"✗ Path in POPPLER_PATH does not exist: {poppler_path}")
    else:
        print("✗ POPPLER_PATH environment variable is not set")
    
    # Check common installation paths
    print("\nChecking common installation paths...")
    common_paths = [
        r"C:\poppler\Library\bin",
        r"C:\poppler\bin",
        r"C:\Program Files\poppler\bin",
        r"C:\Program Files (x86)\poppler\bin",
        os.path.join(os.path.expanduser("~"), "poppler", "bin"),
        os.path.join(os.path.expanduser("~"), "poppler", "Library", "bin"),
    ]
    
    found = False
    for path in common_paths:
        pdftoppm = os.path.join(path, "pdftoppm.exe")
        if os.path.exists(pdftoppm):
            print(f"✓ Found Poppler at: {path}")
            found = True
            break
    
    if not found:
        print("✗ Poppler not found in common installation paths")
    
    # Try to import and test pdf2image
    print("\nTesting pdf2image import...")
    try:
        from pdf2image import convert_from_path
        print("✓ pdf2image is installed")
        
        # Try to get poppler info (this will fail if poppler is not in PATH)
        try:
            # This is a simple test - we'll just check if we can call the function
            # without actually converting a PDF
            print("\nTesting Poppler accessibility...")
            # We can't easily test without a PDF file, so we'll just check if the module loads
            print("✓ pdf2image module loaded successfully")
            print("\n⚠ Note: Full functionality test requires a PDF file.")
            print("   If you encounter errors when processing PDFs, Poppler may not be in PATH.")
        except Exception as e:
            print(f"✗ Error testing Poppler: {e}")
            return False
    except ImportError:
        print("✗ pdf2image is not installed")
        print("  Install with: pip install pdf2image")
        return False
    
    print("\n" + "=" * 50)
    if found or poppler_path:
        print("✓ Poppler appears to be installed!")
        print("\nIf you still encounter errors:")
        print("1. Make sure the Poppler 'bin' folder is in your system PATH")
        print("2. Or set POPPLER_PATH environment variable")
        print("3. Restart your terminal/IDE after setting PATH")
        return True
    else:
        print("✗ Poppler is not properly installed or not in PATH")
        print("\nTo install Poppler:")
        print("1. Download from: https://github.com/oschwartz10612/poppler-windows/releases/")
        print("2. Extract to C:\\poppler (or another location)")
        print("3. Add the 'bin' folder to your PATH, or set POPPLER_PATH")
        print("\nSee POPPLER_SETUP.md for detailed instructions.")
        return False

if __name__ == "__main__":
    success = check_poppler()
    sys.exit(0 if success else 1)

