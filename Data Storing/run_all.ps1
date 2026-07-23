$ErrorActionPreference = "Stop"

if (-not (Test-Path ".\.env")) {
    throw "File .env belum tersedia. Salin .env.example menjadi .env."
}

if (-not (Test-Path ".\.venv")) {
    python -m venv .venv
}

.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt

python -m src.database.main all --reset

if ($LASTEXITCODE -ne 0) {
    throw "Database pipeline gagal dengan exit code $LASTEXITCODE"
}

Write-Host ""
Write-Host "Database selesai dibuat, diisi, dan diverifikasi."
Write-Host "Laporan: reports\database_report.json"
