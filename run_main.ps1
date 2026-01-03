# PowerShell script to run main.py and capture all output
$ErrorActionPreference = "Continue"

Write-Host "Running main.py..." -ForegroundColor Green

python main.py 2>&1 | Tee-Object -FilePath "main_output.log"

$exitCode = $LASTEXITCODE
Write-Host "`nExit code: $exitCode" -ForegroundColor $(if ($exitCode -eq 0) { "Green" } else { "Red" })

Write-Host "`nListing generated plots:" -ForegroundColor Cyan
if (Test-Path "plots") {
    Get-ChildItem "plots\*.png" | ForEach-Object {
        Write-Host "  $($_.Name) - $([math]::Round($_.Length/1KB, 2)) KB"
    }
} else {
    Write-Host "  No plots directory found"
}
