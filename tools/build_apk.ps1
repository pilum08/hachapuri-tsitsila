# Сборка APK «Хачапури Цицила» (Windows, PowerShell).
# Использование:  pwsh -File tools/build_apk.ps1
# Можно переопределить пути: -Godot "C:\Godot\Godot_v4.7.2-stable_win64_console.exe" -Out "build\hachapuri-tsitsila.apk"
param(
    [string]$Preset = "Android",
    [string]$Out = "build/hachapuri-tsitsila.apk",
    [string]$Godot = ""
)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

function Find-First($paths) {
    foreach ($p in $paths) { if ($p -and (Test-Path -LiteralPath $p)) { return (Resolve-Path -LiteralPath $p).Path } }
    return $null
}

# --- Godot 4.7.2 ---
if (-not $Godot) {
    $Godot = Find-First @(
        (Join-Path $root ".tools\godot\Godot_v4.7.2-stable_win64_console.exe"),
        (Join-Path $root ".tools\godot\Godot_v4.7.2-stable_win64.exe")
    )
    if (-not $Godot) {
        $cmd = Get-Command "godot*" -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($cmd) { $Godot = $cmd.Source }
    }
}
if (-not $Godot) { throw "Godot 4.7.2 не найден. Скачайте Godot_v4.7.2-stable_win64.exe.zip, распакуйте в .tools\godot или передайте -Godot <путь>." }
Write-Host "Godot: $Godot"

# --- JDK 17 ---
if (-not $env:JAVA_HOME -or -not (Test-Path (Join-Path $env:JAVA_HOME "bin\java.exe"))) {
    $jdkDirs = Get-ChildItem (Join-Path $root ".tools\jdk") -Directory -ErrorAction SilentlyContinue
    if ($jdkDirs) { $env:JAVA_HOME = $jdkDirs[0].FullName }
}
if (-not $env:JAVA_HOME) { throw "JDK 17 не найден. Установите Temurin 17 (winget install EclipseAdoptium.Temurin.17.JDK) или распакуйте в .tools\jdk." }
Write-Host "JAVA_HOME: $env:JAVA_HOME"

# --- Android SDK ---
if (-not $env:ANDROID_HOME) {
    $sdk = Join-Path $root ".tools\android-sdk"
    if (Test-Path $sdk) { $env:ANDROID_HOME = (Resolve-Path $sdk).Path }
}
if (-not $env:ANDROID_HOME) { throw "Android SDK не найден. Установите platform-tools, platforms;android-36, build-tools;36.0.0 и распакуйте в .tools\android-sdk." }
$env:ANDROID_SDK_ROOT = $env:ANDROID_HOME
Write-Host "ANDROID_HOME: $env:ANDROID_HOME"
$env:Path = (Join-Path $env:JAVA_HOME "bin") + ";" + (Join-Path $env:ANDROID_HOME "platform-tools") + ";" + $env:Path

# --- Проверяем ключевые компоненты ---
if (-not (Test-Path -LiteralPath (Join-Path $env:ANDROID_HOME "build-tools\36.0.0\apksigner.bat"))) {
    throw "В Android SDK нет build-tools;36.0.0 (apksigner.bat). Установите через sdkmanager."
}
$templates = Join-Path $env:APPDATA "Godot\export_templates\4.7.2.stable\android_debug.apk"
if (-not (Test-Path -LiteralPath $templates)) {
    throw "Не установлены шаблоны экспорта Android для Godot 4.7.2. Скачайте Godot_v4.7.2-stable_export_templates.tpz и распакуйте android_debug.apk, android_release.apk и version.txt в $env:APPDATA\Godot\export_templates\4.7.2.stable."
}

$outPath = Join-Path $root $Out
New-Item -ItemType Directory -Force -Path (Split-Path -Parent $outPath) | Out-Null
if (Test-Path -LiteralPath $outPath) { Remove-Item -LiteralPath $outPath -Force }

Write-Host "Экспорт APK (debug, подпись debug-ключом)..."
& $Godot --headless --path $root --export-debug $Preset $outPath
if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $outPath)) { throw "Экспорт не удался (код $LASTEXITCODE)." }
$size = [math]::Round((Get-Item -LiteralPath $outPath).Length / 1MB, 1)
Write-Host "Готово: $outPath ($size МБ)"

