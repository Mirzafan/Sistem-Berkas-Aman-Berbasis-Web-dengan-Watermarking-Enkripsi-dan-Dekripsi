# PowerShell script to help install Poppler for Windows
# This script downloads and sets up Poppler automatically

Write-Host "Poppler Installation Helper for Windows" -ForegroundColor Cyan
Write-Host "=" * 50

$popplerDir = "C:\poppler"
$downloadUrl = "https://github.com/oschwartz10612/poppler-windows/releases/download/v23.11.0-0/Release-23.11.0-0.zip"
$zipFile = "$env:TEMP\poppler.zip"

# Check if Poppler is already installed
$existingPaths = @(
    "C:\poppler\Library\bin",
    "C:\poppler\bin",
    "$env:USERPROFILE\poppler\Library\bin",
    "$env:USERPROFILE\poppler\bin"
)

$found = $false
foreach ($path in $existingPaths) {
    if (Test-Path (Join-Path $path "pdftoppm.exe")) {
        Write-Host "`n✓ Poppler found at: $path" -ForegroundColor Green
        Write-Host "`nTo use it, set the POPPLER_PATH environment variable:" -ForegroundColor Yellow
        Write-Host "  setx POPPLER_PATH `"$path`"" -ForegroundColor White
        Write-Host "`nOr add it to your PATH environment variable." -ForegroundColor Yellow
        $found = $true
        break
    }
}

if ($found) {
    Write-Host "`nPoppler is already installed. Exiting." -ForegroundColor Green
    exit 0
}

Write-Host "`nPoppler not found. Installation options:" -ForegroundColor Yellow
Write-Host "`nOption 1: Manual Installation (Recommended)" -ForegroundColor Cyan
Write-Host "1. Download Poppler from: https://github.com/oschwartz10612/poppler-windows/releases/"
Write-Host "2. Extract to: $popplerDir"
Write-Host "3. Run this command to set POPPLER_PATH:"
Write-Host "   setx POPPLER_PATH `"$popplerDir\Library\bin`"" -ForegroundColor White
Write-Host "4. Restart your terminal/IDE"

Write-Host "`nOption 2: Automatic Download (Requires Internet)" -ForegroundColor Cyan
$response = Read-Host "Would you like to download Poppler automatically? (y/n)"

if ($response -eq "y" -or $response -eq "Y") {
    Write-Host "`nDownloading Poppler..." -ForegroundColor Yellow
    
    try {
        # Check if Invoke-WebRequest is available
        if (Get-Command Invoke-WebRequest -ErrorAction SilentlyContinue) {
            Invoke-WebRequest -Uri $downloadUrl -OutFile $zipFile -UseBasicParsing
            Write-Host "✓ Download complete" -ForegroundColor Green
            
            Write-Host "`nExtracting to $popplerDir..." -ForegroundColor Yellow
            if (Test-Path $popplerDir) {
                Remove-Item $popplerDir -Recurse -Force
            }
            
            # Extract using .NET
            Add-Type -AssemblyName System.IO.Compression.FileSystem
            [System.IO.Compression.ZipFile]::ExtractToDirectory($zipFile, $popplerDir)
            
            Write-Host "✓ Extraction complete" -ForegroundColor Green
            
            # Find the bin directory
            $binPath = Get-ChildItem -Path $popplerDir -Recurse -Filter "pdftoppm.exe" | Select-Object -First 1 -ExpandProperty DirectoryName
            
            if ($binPath) {
                Write-Host "`n✓ Poppler installed successfully!" -ForegroundColor Green
                Write-Host "`nBin directory: $binPath" -ForegroundColor Cyan
                Write-Host "`nTo use Poppler, set the environment variable:" -ForegroundColor Yellow
                Write-Host "  setx POPPLER_PATH `"$binPath`"" -ForegroundColor White
                Write-Host "`nThen restart your terminal/IDE." -ForegroundColor Yellow
                
                # Ask if user wants to set it now
                $setNow = Read-Host "`nSet POPPLER_PATH now? (y/n)"
                if ($setNow -eq "y" -or $setNow -eq "Y") {
                    [System.Environment]::SetEnvironmentVariable("POPPLER_PATH", $binPath, "User")
                    Write-Host "✓ POPPLER_PATH set! Please restart your terminal/IDE." -ForegroundColor Green
                }
            } else {
                Write-Host "✗ Could not find pdftoppm.exe after extraction" -ForegroundColor Red
            }
            
            # Clean up
            Remove-Item $zipFile -ErrorAction SilentlyContinue
        } else {
            Write-Host "✗ Invoke-WebRequest not available. Please download manually." -ForegroundColor Red
        }
    } catch {
        Write-Host "✗ Error during download: $_" -ForegroundColor Red
        Write-Host "`nPlease download manually from: https://github.com/oschwartz10612/poppler-windows/releases/" -ForegroundColor Yellow
    }
} else {
    Write-Host "`nPlease follow the manual installation steps above." -ForegroundColor Yellow
}

Write-Host "`n" + ("=" * 50)

