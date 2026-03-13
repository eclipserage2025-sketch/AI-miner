# AI Monero Miner Auto-Installer for Windows

Write-Host "--- AI Monero Miner Installation ---" -Foreground Cyan

# Check for Python
Write-Host "Checking for Python..."
$pythonCheck = python --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "Error: Python is not installed or not in PATH." -Foreground Red
    Write-Host "Please install Python from https://www.python.org/"
    exit 1
}
Write-Host "Found: $pythonCheck"

# Install dependencies
Write-Host "Installing dependencies..."
python -m pip install -r requirements.txt

if ($LASTEXITCODE -eq 0) {
    Write-Host "Dependencies installed successfully!" -Foreground Green
} else {
    Write-Host "Error: Failed to install dependencies." -Foreground Red
    exit 1
}

Write-Host ""
Write-Host "Installation Complete!" -Foreground Cyan
Write-Host "To start the miner, run 'start_miner.bat' or use the command:"
Write-Host "  python miner/main.py"
Write-Host ""
Write-Host "Note: You can edit config.yaml to change pool and AI settings."
