param(
    [ValidateSet('1', '2', '3', '4')]
    [string]$BrowserChoice
)

$ErrorActionPreference = 'Stop'

$root = $PSScriptRoot
$backend = Join-Path $root 'backend'
$frontend = Join-Path $root 'frontend'
$aiml = Join-Path $root 'aiml'
$python = Join-Path $aiml '.venv\Scripts\python.exe'
$pnpm = Join-Path $env:LOCALAPPDATA 'pnpm\.tools\pnpm\12.3.4\bin\pnpm.CMD'
$database = Join-Path $backend 'data\healthlens.sqlite3'
$url = 'http://localhost:3000'

if (-not (Test-Path $python)) {
    throw "Python environment not found: $python"
}
if (-not (Test-Path (Join-Path $frontend 'node_modules'))) {
    throw 'Frontend packages are missing. From frontend, run pnpm install once, then retry.'
}
if (-not (Test-Path $pnpm)) {
    $pnpmCommand = Get-Command 'pnpm.cmd' -ErrorAction SilentlyContinue
    if ($pnpmCommand) {
        $pnpm = $pnpmCommand.Source
    } else {
        throw 'pnpm was not found. Install the project-pinned pnpm version and retry.'
    }
}

foreach ($port in 3000, 8000) {
    $listener = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
    if ($listener) {
        throw "Port $port is already in use. Stop the existing HealthLens service before running this launcher."
    }
}

if (-not $BrowserChoice) {
    Write-Host ''
    Write-Host 'Choose the browser to open HealthLens:'
    Write-Host '  1. Chrome'
    Write-Host '  2. Brave'
    Write-Host '  3. Microsoft Edge'
    Write-Host '  4. Default browser'
    $BrowserChoice = Read-Host 'Enter 1, 2, 3, or 4'
}
$choice = $BrowserChoice

$browserCandidates = switch ($choice) {
    '1' {
        @(
            (Join-Path $env:ProgramFiles 'Google\Chrome\Application\chrome.exe'),
            (Join-Path ${env:ProgramFiles(x86)} 'Google\Chrome\Application\chrome.exe'),
            (Join-Path $env:LOCALAPPDATA 'Google\Chrome\Application\chrome.exe')
        )
    }
    '2' {
        @(
            (Join-Path $env:ProgramFiles 'BraveSoftware\Brave-Browser\Application\brave.exe'),
            (Join-Path ${env:ProgramFiles(x86)} 'BraveSoftware\Brave-Browser\Application\brave.exe'),
            (Join-Path $env:LOCALAPPDATA 'BraveSoftware\Brave-Browser\Application\brave.exe')
        )
    }
    '3' {
        @(
            (Join-Path ${env:ProgramFiles(x86)} 'Microsoft\Edge\Application\msedge.exe'),
            (Join-Path $env:ProgramFiles 'Microsoft\Edge\Application\msedge.exe')
        )
    }
    '4' { @() }
    default { throw 'Choose one of the listed browser options.' }
}
$browser = $browserCandidates | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
if ($choice -ne '4' -and -not $browser) {
    throw 'That browser is not installed in its standard location. Choose Default browser or install the browser first.'
}

$env:HEALTHLENS_AUTH_MODE = 'local'
$env:APP_ENV = 'development'
$env:RENDER = ''
$env:HEALTHLENS_DB_PATH = $database
$env:HEALTHLENS_AIML_PATH = $aiml
$env:HEALTHLENS_CORS_ORIGINS = 'http://localhost:3000,http://127.0.0.1:3000'
$env:PYTHONPATH = "$backend;$aiml"
$env:NEXT_PUBLIC_AUTH_MODE = 'local'
$env:NEXT_PUBLIC_API_BASE_URL = 'http://localhost:8000'
$env:NODE_ENV = 'development'
Remove-Item Env:PORT -ErrorAction SilentlyContinue

$backendProcess = Start-Process `
    -FilePath $python `
    -ArgumentList @('-m', 'uvicorn', 'app.main:app', '--host', '127.0.0.1', '--port', '8000') `
    -WorkingDirectory $backend `
    -PassThru

$frontendProcess = Start-Process `
    -FilePath $pnpm `
    -ArgumentList @('run', 'dev') `
    -WorkingDirectory $frontend `
    -PassThru

try {
    $backendReady = $false
    for ($attempt = 0; $attempt -lt 40; $attempt++) {
        try {
            $health = Invoke-RestMethod -Uri 'http://127.0.0.1:8000/health' -TimeoutSec 2
            if ($health.status -eq 'ok' -and $health.databaseAvailable) {
                $backendReady = $true
                break
            }
        } catch {
            Start-Sleep -Seconds 2
        }
    }
    if (-not $backendReady) {
        throw 'Backend did not become ready. Check the backend window for errors.'
    }

    $frontendReady = $false
    for ($attempt = 0; $attempt -lt 45; $attempt++) {
        try {
            $page = Invoke-WebRequest -Uri $url -TimeoutSec 2 -UseBasicParsing
            if ($page.StatusCode -eq 200) {
                $frontendReady = $true
                break
            }
        } catch {
            Start-Sleep -Seconds 2
        }
    }
    if (-not $frontendReady) {
        throw 'Frontend did not become ready. Check the frontend window for errors.'
    }
} catch {
    if ($backendProcess -and -not $backendProcess.HasExited) {
        Stop-Process -Id $backendProcess.Id -ErrorAction SilentlyContinue
    }
    if ($frontendProcess -and -not $frontendProcess.HasExited) {
        Stop-Process -Id $frontendProcess.Id -ErrorAction SilentlyContinue
    }
    throw
}

if ($browser) {
    Start-Process -FilePath $browser -ArgumentList $url
} else {
    Start-Process $url
}

Write-Host ''
Write-Host "HealthLens is ready at $url"
Write-Host "API health: http://localhost:8000/health"
Write-Host "Local database: $database"
Write-Host 'Keep both service windows open. Stop each server with Ctrl+C in its window.'
