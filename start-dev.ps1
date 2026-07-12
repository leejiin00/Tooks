$backendPort = 8001
$frontendPort = 5173

function Free-Port($port) {
    $conn = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue
    if ($conn) {
        foreach ($c in $conn) {
            Write-Host "Port $port occupé par le PID $($c.OwningProcess), arrêt..."
            Stop-Process -Id $c.OwningProcess -Force -ErrorAction SilentlyContinue
        }
        Start-Sleep -Seconds 1
    }
}

Write-Host "Starting Supabase..."
npx supabase start

Free-Port $backendPort
Write-Host "Starting backend (FastAPI)..."
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\backend'; venv\Scripts\activate; uvicorn main:app --reload --port $backendPort"

Free-Port $frontendPort
Write-Host "Starting frontend (Vite)..."
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\frontend'; npm run dev"

Write-Host "Waiting for frontend to be ready..."
Start-Sleep -Seconds 5
Start-Process "http://localhost:$frontendPort"

Write-Host "All services launched in separate windows."
