$ErrorActionPreference = "Continue"

# kill stale
Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*hades_kb_server*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue; Write-Output ("killed " + $_.ProcessId) }
Start-Sleep -Seconds 2

$py = "C:\Users\HPCT\tools\python\python.exe"
Write-Output ("python_exists=" + (Test-Path $py))
& $py --version

$logDir = "D:\hades-kb\_logs"
if (-not (Test-Path $logDir)) { New-Item -ItemType Directory -Force -Path $logDir | Out-Null }

$env:PYTHONIOENCODING = "utf-8"
$args = @("-u", "D:\hades-kb\hades_kb_server.py", "--host", "0.0.0.0", "--port", "8137", "--token", "vmdev")
Start-Process -FilePath $py -ArgumentList $args -WorkingDirectory "D:\hades-kb" -WindowStyle Hidden `
    -RedirectStandardOutput "$logDir\kb.out" -RedirectStandardError "$logDir\kb.err"

for ($i = 1; $i -le 40; $i++) {
    Start-Sleep -Seconds 1
    try {
        $r = Invoke-WebRequest -Uri "http://127.0.0.1:8137/health" -UseBasicParsing -TimeoutSec 2
        if ($r.StatusCode -eq 200) { Write-Output ("started_in=" + $i + "s"); break }
    } catch { }
}

try {
    $h = Invoke-WebRequest -Uri "http://127.0.0.1:8137/health" -UseBasicParsing -TimeoutSec 5
    Write-Output ("HEALTH=" + $h.Content)
} catch { Write-Output ("HEALTH_FAIL=" + $_.Exception.Message) }

Write-Output "--- listening ---"
Get-NetTCPConnection -LocalPort 8137 -State Listen -ErrorAction SilentlyContinue |
    ForEach-Object { Write-Output ("  " + $_.LocalAddress + ":" + $_.LocalPort) }

Write-Output "--- err log tail ---"
if (Test-Path "$logDir\kb.err") { Get-Content "$logDir\kb.err" -Tail 5 }
