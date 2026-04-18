# Script to run the log classification project components

function Start-Backend {
    Write-Host "Starting Backend Server..." -ForegroundColor Green
    Start-Process -FilePath "powershell" -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot'; .\venv\Scripts\python -m uvicorn server:app --reload --port 8000"
}

function Start-Frontend {
    Write-Host "Starting Frontend Dashboard..." -ForegroundColor Green
    Start-Process -FilePath "powershell" -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot'; .\venv\Scripts\python -m streamlit run app.py"
}

# Check if venv exists
if (-not (Test-Path "venv")) {
    Write-Error "Virtual environment not found! Please ensure 'venv' exists."
    exit 1
}

# Install dependencies if needed (just to be safe)
# .\venv\Scripts\pip install plotly | Out-Null

Start-Backend
Start-Sleep -Seconds 3
Start-Frontend

Write-Host "Both services are starting in new windows." -ForegroundColor Cyan
