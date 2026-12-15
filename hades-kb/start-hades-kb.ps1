# Hades Knowledge Base service launcher (ASCII only - safe for PowerShell 5.1)
# Usage: powershell -ExecutionPolicy Bypass -File start-hades-kb.ps1 [-LocalOnly]
#   default  : listen on 0.0.0.0 (LAN access, token required)
#   -LocalOnly: listen on 127.0.0.1 only
# Skips if the service is already running.

param([switch]$LocalOnly)

$ErrorActionPreference = 'Stop'

$KB_DIR  = $PSScriptRoot
$PROJECT = Split-Path -Parent $KB_DIR
$LOG_DIR = Join-Path $PROJECT '_work'
$PORT    = 8137
$TOKEN   = 'localdev'
$BIND    = if ($LocalOnly) { '127.0.0.1' } else { '0.0.0.0' }

if (-not (Test-Path $KB_DIR)) {
    Write-Host "[FAIL] kb dir not found: $KB_DIR"
    exit 1
}
if (-not (Test-Path $LOG_DIR)) { New-Item -ItemType Directory -Force -Path $LOG_DIR | Out-Null }

# Already running?
try {
    $r = Invoke-WebRequest -Uri "http://127.0.0.1:$PORT/health" -UseBasicParsing -TimeoutSec 3
    if ($r.StatusCode -eq 200) {
        Write-Host "[SKIP] hades-kb already running on port $PORT"
        exit 0
    }
} catch { }

# Kill stale instances
Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like '*hades_kb_server*' } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Sleep -Milliseconds 600

$env:PYTHONIOENCODING = 'utf-8'
$server = Join-Path $KB_DIR 'hades_kb_server.py'
$outLog = Join-Path $LOG_DIR 'kb.out'
$errLog = Join-Path $LOG_DIR 'kb.err'

Start-Process -FilePath 'python' `
    -ArgumentList @('-u', $server, '--host', $BIND, '--port', "$PORT", '--token', $TOKEN) `
    -WorkingDirectory $KB_DIR -WindowStyle Hidden `
    -RedirectStandardOutput $outLog -RedirectStandardError $errLog

for ($i = 1; $i -le 30; $i++) {
    Start-Sleep -Seconds 1
    try {
        $r = Invoke-WebRequest -Uri "http://127.0.0.1:$PORT/health" -UseBasicParsing -TimeoutSec 2
        if ($r.StatusCode -eq 200) {
            Write-Host "[OK] hades-kb started on ${BIND}:$PORT (${i}s)"
            exit 0
        }
    } catch { }
}

Write-Host "[FAIL] start timeout. See: $errLog"
if (Test-Path $errLog) { Get-Content $errLog -Tail 20 }
exit 1
