$ErrorActionPreference = "Stop"

python -m src.scraping.main `
    --max-items 100 `
    --max-scrolls 40

if ($LASTEXITCODE -ne 0) {
    throw "Scraping failed with exit code $LASTEXITCODE"
}

Write-Host ""
Write-Host "Scraping completed."
Write-Host "Raw data: data\raw"
Write-Host "Reports:  data\reports\scraping"
