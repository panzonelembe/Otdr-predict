# Inicia o backend FastAPI e o frontend Next.js em simultaneo
$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "  OTDR Predict - A iniciar o sistema     " -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan

# 1. Verificar ambiente virtual do backend
$VenvPython = Join-Path $Root ".venv\Scripts\python.exe"
if (!(Test-Path $VenvPython)) {
    Write-Host "Ambiente virtual (.venv) nao encontrado. A criar..." -ForegroundColor Yellow
    python -m venv (Join-Path $Root ".venv")
    & $VenvPython -m pip install -r (Join-Path $Root "backend\requirements.txt")
}

# 2. Iniciar backend FastAPI
Write-Host "A iniciar o backend FastAPI em http://127.0.0.1:8000 ..." -ForegroundColor Green
$BackendProcess = Start-Process -FilePath $VenvPython -ArgumentList "-m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000" -WorkingDirectory (Join-Path $Root "backend") -PassThru

# 3. Iniciar frontend Next.js
Write-Host "A iniciar o frontend Next.js em http://localhost:3000 ..." -ForegroundColor Green
$FrontDir = Join-Path $Root "otdr-predict-front"
$FrontendProcess = Start-Process -FilePath "npm.cmd" -ArgumentList "run dev" -WorkingDirectory $FrontDir -PassThru

Write-Host ""
Write-Host "Sistema em execucao:" -ForegroundColor Cyan
Write-Host "  -> Backend API:  http://127.0.0.1:8000 (Docs: http://127.0.0.1:8000/docs)" -ForegroundColor Gray
Write-Host "  -> Frontend App: http://localhost:3000" -ForegroundColor Gray
Write-Host ""
Write-Host "Pressione qualquer tecla ou feche esta janela para terminar ambos os processos..." -ForegroundColor Yellow

try {
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
} finally {
    Write-Host "A encerrar processos..." -ForegroundColor Yellow
    if ($BackendProcess -and !$BackendProcess.HasExited) { Stop-Process -Id $BackendProcess.Id -Force -ErrorAction SilentlyContinue }
    if ($FrontendProcess -and !$FrontendProcess.HasExited) { Stop-Process -Id $FrontendProcess.Id -Force -ErrorAction SilentlyContinue }
    Write-Host "Processos encerrados com sucesso." -ForegroundColor Green
}
