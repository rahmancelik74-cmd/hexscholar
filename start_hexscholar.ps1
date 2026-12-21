# HexScholar One-Command Local Launcher (FastAPI Backend + Next.js Dashboard)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "Starting HexScholar FastAPI Backend on http://localhost:8000 ..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$root\backend'; & '$root\.venv\Scripts\uvicorn.exe' app.main:app --reload --port 8000"

Write-Host "Starting HexScholar Next.js Dashboard on http://localhost:3000 ..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$root\frontend'; npm run dev"

Write-Host ""
Write-Host "Both servers are starting in separate windows!" -ForegroundColor Yellow
Write-Host "  1) Dashboard : http://localhost:3000"
Write-Host "  2) API Docs  : http://localhost:8000/docs"
Write-Host "  3) Slides    : $root\docs\HexScholar_Slides.html"
