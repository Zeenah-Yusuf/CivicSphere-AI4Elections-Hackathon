# One-step setup on Windows. Run in PowerShell inside the project folder:
#   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
#   .\setup.ps1
$ErrorActionPreference = "Stop"
if (-not (Get-Command python -ErrorAction SilentlyContinue)) { Write-Host "Python not found. Install Python 3.10-3.12 from python.org and tick 'Add python.exe to PATH'." -ForegroundColor Red; exit 1 }
python --version
if (-not (Test-Path .venv)) { python -m venv .venv }
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env; Write-Host "Created .env - open it and fill DATABASE_URL and ADMIN_KEY (see SETUP_NEW_PC.md step 6)." -ForegroundColor Yellow }
Write-Host "Setup finished. Next: edit .env, then run: python -m scripts.check_env" -ForegroundColor Green
