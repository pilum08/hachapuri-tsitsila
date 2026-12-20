# Запуск набора Photoshop-сценариев из art-source/photoshop (Windows PowerShell).
# Пример:  powershell -ExecutionPolicy Bypass -File tools\run_photoshop_batch.ps1 -Scripts _run_asset_gia.jsx,_run_asset_tamara.jsx,_run_asset_khinkali.jsx,_run_asset_hachapuri.jsx,_run_asset_interior.jsx,_run_card_day.jsx,_run_crops.jsx
param(
    [string[]]$Scripts = @('_run_asset_gia.jsx','_run_asset_tamara.jsx','_run_asset_khinkali.jsx','_run_asset_hachapuri.jsx','_run_asset_interior.jsx','_run_card_day.jsx','_run_crops.jsx'),
    [string]$PhotoshopDir = (Join-Path (Split-Path -Parent $PSScriptRoot) 'art-source\photoshop')
)
$ErrorActionPreference = 'Continue'
$pipe = Join-Path $PhotoshopDir 'photoshop_batch_log.txt'
"begin $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" | Out-File -Encoding UTF8 $pipe
try {
    $ps = New-Object -ComObject Photoshop.Application
    $ps.Visible = $true
    foreach ($s in $Scripts) {
        $path = Join-Path $PhotoshopDir $s
        if (-not (Test-Path -LiteralPath $path)) { "$s NOT FOUND" | Out-File -Encoding UTF8 -Append $pipe; continue }
        try {
            $ps.DoJavaScriptFile($path) | Out-Null
            "$s done $(Get-Date -Format 'HH:mm:ss')" | Out-File -Encoding UTF8 -Append $pipe
        } catch {
            "$s COM ERR: $($_.Exception.Message)" | Out-File -Encoding UTF8 -Append $pipe
        }
    }
} catch {
    "pipeline ERR: $($_.Exception.Message)" | Out-File -Encoding UTF8 -Append $pipe
}
"finished $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" | Out-File -Encoding UTF8 -Append $pipe
Get-Content -LiteralPath $pipe -Encoding UTF8 | Select-Object -Last 12
