Write-Host "Starting Supabase..."
npx supabase start

Write-Host "Building frontend..."
Push-Location "$PSScriptRoot\frontend"
npm run build
Pop-Location

Write-Host "Starting backend (FastAPI, no reload)..."
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\backend'; venv\Scripts\activate; uvicorn main:app --port 8001"

Write-Host "Starting frontend preview..."
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\frontend'; npm run preview"

Write-Host "All services launched in separate windows (preprod mode)."
