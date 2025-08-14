# Check if virtual environment exists and activate it
if (Test-Path ".venv") {
    . .venv/Scripts/Activate.ps1
} else {
    Write-Host "Virtual environment not found. Creating one..."
    python -m venv .venv
    . .venv/Scripts/Activate.ps1
    pip install -r requirements.txt
}

# Start the server in background
$server = Start-Process -FilePath "python" -ArgumentList "run.py" -PassThru -WindowStyle Hidden

# Wait for server to start
Write-Host "Waiting for server to start..."
Start-Sleep -Seconds 5

# Run the test script
python test_api.py

# Clean up: stop the server
Stop-Process -Id $server.Id
