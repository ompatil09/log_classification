# Script to run the log classification project (React Frontend + Python Backend)

function Start-Backend {
    Write-Host "🚀 Starting Python Backend..." -ForegroundColor Green
    Start-Process -FilePath "powershell" -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot'; .\venv\Scripts\python -m uvicorn server:app --reload --port 8000"
}

function Start-Frontend {
    Write-Host "🎨 Starting React Frontend..." -ForegroundColor Cyan
    Start-Process -FilePath "powershell" -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot/frontend'; npm run dev"
}

# Check if venv exists
if (-not (Test-Path "venv")) {
    Write-Error "Virtual environment not found! Please ensure 'venv' exists."
    exit 1
}

Start-Backend
Start-Sleep -Seconds 2
Start-Frontend

Write-Host "✅ Both services started!" -ForegroundColor Yellow
Write-Host "   - Backend: http://127.0.0.1:8000"
Write-Host "   - Frontend: http://localhost:5173"
