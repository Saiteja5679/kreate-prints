$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Backend = Join-Path $Root 'backend'
$Frontend = Join-Path $Root 'frontend'
if (!(Test-Path (Join-Path $Backend '.env'))) {
  Copy-Item (Join-Path $Backend '.env.example') (Join-Path $Backend '.env')
  $LocalKey = [guid]::NewGuid().ToString('N')
  $EnvFile = Join-Path $Backend '.env'
  (Get-Content $EnvFile -Raw).Replace('replace-with-a-long-random-secret', $LocalKey) | Set-Content $EnvFile
  Write-Host "Local admin key: $LocalKey" -ForegroundColor Yellow
}
if (!(Test-Path (Join-Path $Frontend '.env.local'))) { Copy-Item (Join-Path $Frontend '.env.example') (Join-Path $Frontend '.env.local') }
Write-Host 'Preparing FastAPI backend...' -ForegroundColor Green
Start-Process powershell -ArgumentList '-NoExit','-Command',"cd '$Backend'; if (!(Test-Path venv)) { python -m venv venv }; .\\venv\\Scripts\\Activate.ps1; pip install -r requirements.txt; python seed_products.py; uvicorn app.main:app --reload --port 8000"
Write-Host 'Preparing Next.js frontend...' -ForegroundColor Green
Start-Process powershell -ArgumentList '-NoExit','-Command',"cd '$Frontend'; npm install; npm run dev"
Write-Host 'Backend: http://localhost:8000/docs' -ForegroundColor Cyan
Write-Host 'Frontend: http://localhost:3000' -ForegroundColor Cyan
Write-Host 'Admin: http://localhost:3000/admin (requires ADMIN_API_KEY from backend/.env)' -ForegroundColor Cyan
