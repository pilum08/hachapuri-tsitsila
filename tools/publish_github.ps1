# Публикация репозитория и APK на GitHub (запускать ПОСЛЕ самостоятельной авторизации: gh auth login).
# Использование:  powershell -ExecutionPolicy Bypass -File tools\publish_github.ps1
param(
    [string]$RepoName = "hachapuri-tsitsila",
    [string]$Visibility = "private",
    [string]$Apk = "build/hachapuri-tsitsila.apk",
    [string]$Tag = "v1.1.0"
)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

if (-not (Get-Command gh -ErrorAction SilentlyContinue)) { throw "GitHub CLI (gh) не найден. Установите: winget install GitHub.cli" }
& gh auth status *> $null
if ($LASTEXITCODE -ne 0) {
    Write-Host "GitHub CLI не авторизован. Выполните в своём терминале: gh auth login"
    Write-Host "Пароль в чат/скрипт не передавайте. После входа запустите скрипт снова."
    exit 1
}
$apkPath = Join-Path $root $Apk
if (-not (Test-Path -LiteralPath $apkPath)) { throw "APK не найден: $apkPath. Сначала соберите его: powershell -ExecutionPolicy Bypass -File tools\build_apk.ps1" }

$remote = & git remote get-url origin 2>$null
if ($LASTEXITCODE -ne 0 -or -not $remote) {
    $visFlag = if ($Visibility -eq "public") { "--public" } else { "--private" }
    Write-Host "Создаю приватный репозиторий $RepoName и отправляю ветку main..."
    & gh repo create $RepoName $visFlag --source . --remote origin --push
    if ($LASTEXITCODE -ne 0) { throw "Не удалось создать репозиторий через gh. Создайте пустой репозиторий вручную, затем: git remote add origin <URL>; git push -u origin main" }
} else {
    Write-Host "Отправляю коммиты в origin..."
    & git push -u origin main
    if ($LASTEXITCODE -ne 0) { throw "git push не удался." }
}
if (-not (& git tag --list $Tag)) { & git tag -a $Tag -m "Хачапури Цицила $Tag" }
& git push origin $Tag
& gh release create $Tag $apkPath --title "Хачапури Цицила $Tag" --notes "Новая живописная графика: 79 обновлённых PNG, обновлённые скриншоты и README. APK для Android (debug-подпись), альбомная ориентация. Подробности в README."
Write-Host "Релиз опубликован. APK прикреплён к релизу $Tag."


