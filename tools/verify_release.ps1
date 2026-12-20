# Финальная проверка релиза «Хачапури Цицила».
# Запуск: powershell -ExecutionPolicy Bypass -File tools\verify_release.ps1
param(
    [string]$Apk = "build\hachapuri-tsitsila.apk"
)
$ErrorActionPreference = "Continue"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
$ok = $true

# 1. Автотесты
$godot = Join-Path $root ".tools\godot\Godot_v4.7.2-stable_win64_console.exe"
if (-not (Test-Path -LiteralPath $godot)) { $godot = "godot" }
$log = [System.IO.Path]::GetTempFileName()
& $godot --headless --path $root res://tests/test_runner.tscn --quit-after 900 *> $log
$testExit = $LASTEXITCODE
$summary = Select-String -Path $log -Pattern "ТЕСТЫ ЗАВЕРШЕНЫ" | Select-Object -Last 1
Write-Host ("Тесты: " + ($(if ($summary) { $summary.Line } else { "строка итога не найдена" })) + " (код $testExit)")
if ($testExit -ne 0 -or -not $summary -or $summary.Line -notmatch "ошибок 0") { $ok = $false }
Remove-Item -LiteralPath $log -Force -ErrorAction SilentlyContinue

# 2. APK: наличие, размер, package, SDK, архитектуры, подпись
$apkPath = Join-Path $root $Apk
if (-not (Test-Path -LiteralPath $apkPath)) {
    Write-Host "APK не найден: $apkPath"; $ok = $false
} else {
    $sizeMb = [math]::Round((Get-Item -LiteralPath $apkPath).Length / 1MB, 1)
    Write-Host "APK: $apkPath ($sizeMb МБ)"
    $aapt = Join-Path $root ".tools\android-sdk\build-tools\36.0.0\aapt2.exe"
    $apksigner = Join-Path $root ".tools\android-sdk\build-tools\36.0.0\apksigner.bat"
    if (Test-Path -LiteralPath $aapt) {
        $badging = & $aapt dump badging $apkPath 2>$null
        $pkg = ($badging | Select-String "^package:" | Select-Object -First 1).Line
        $label = ($badging | Select-String "^application-label:" | Select-Object -First 1).Line
        $sdk = ($badging | Select-String "^minSdkVersion|^targetSdkVersion" | ForEach-Object { $_.Line.Trim() }) -join "; "
        $native = ($badging | Select-String "^native-code:" | Select-Object -First 1).Line
        Write-Host "  $pkg"; Write-Host "  $label"; Write-Host "  $sdk"; Write-Host "  $native"
        if ($pkg -notmatch "com\.tsitsila\.hachapuri" -or $label -notmatch "Хачапури Цицила") { $ok = $false }
    }
    if (Test-Path -LiteralPath $apksigner) {
        $sig = & $apksigner verify --verbose $apkPath 2>&1
        $verified = $sig -match "^Verifies"
        Write-Host ("  Подпись: " + $(if ($verified) { "проверена" } else { "НЕ проверена" }))
        if (-not $verified) { $ok = $false }
    }
}

# 3. Обязательные документы и отсутствие секретов в индексе
foreach ($f in @("README.md", "CREDITS.md", "export_presets.cfg", "project.godot")) {
    if (-not (Test-Path -LiteralPath (Join-Path $root $f))) { Write-Host "Нет файла: $f"; $ok = $false }
}
$trackedSecrets = git ls-files | Select-String -Pattern "\.(apk|aab|keystore|jks)$|(^|/)\.env$|secret"
if ($trackedSecrets) { Write-Host ("В индексе найдены запрещённые файлы: " + ($trackedSecrets -join ", ")); $ok = $false } else { Write-Host "Секреты/APK в git не отслеживаются: да" }

if ($ok) { Write-Host "ИТОГ: проверка пройдена"; exit 0 } else { Write-Host "ИТОГ: есть замечания"; exit 1 }
