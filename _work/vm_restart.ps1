# VM 渚ч噸鍚?hades-kb 鏈嶅姟锛圓SCII 杈撳嚭锛岄伩鍏嶇紪鐮侀棶棰橈級
$ErrorActionPreference = 'Continue'
$KB = 'D:\hades-kb'
$PY = 'C:\Users\HPCT\tools\python\python.exe'
$PORT = 8137

Write-Host '--- existing processes ---'
Get-CimInstance Win32_Process -Filter "Name='python.exe'" | ForEach-Object {
    if ($_.CommandLine -and $_.CommandLine -like '*hades_kb_server*') {
        Write-Host ("  pid={0} cmd={1}" -f $_.ProcessId, $_.CommandLine)
    }
}

Write-Host '--- stopping ---'
Get-CimInstance Win32_Process -Filter "Name='python.exe'" | ForEach-Object {
    if ($_.CommandLine -and $_.CommandLine -like '*hades_kb_server*') {
        Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue
        Write-Host ("  killed {0}" -f $_.ProcessId)
    }
}
Start-Sleep -Seconds 3

Write-Host '--- starting ---'
$outLog = Join-Path $KB '_work\kb.out'
$errLog = Join-Path $KB '_work\kb.err'
if (-not (Test-Path (Join-Path $KB '_work'))) { New-Item -ItemType Directory -Force (Join-Path $KB '_work') | Out-Null }
Remove-Item $outLog, $errLog -ErrorAction SilentlyContinue

$env:PYTHONIOENCODING = 'utf-8'
Start-Process -FilePath $PY -ArgumentList @('-u', (Join-Path $KB 'hades_kb_server.py'), '--host', '0.0.0.0', '--port', "$PORT", '--token', 'vmdev') -WorkingDirectory $KB -WindowStyle Hidden -RedirectStandardOutput $outLog -RedirectStandardError $errLog

for ($i = 1; $i -le 40; $i++) {
    Start-Sleep -Seconds 1
    try {
        $r = Invoke-WebRequest -Uri "http://127.0.0.1:$PORT/health" -UseBasicParsing -TimeoutSec 2
        if ($r.StatusCode -eq 200) { Write-Host ("--- up after {0}s ---" -f $i); break }
    } catch { }
}

Write-Host '--- kb.out ---'
Get-Content $outLog -ErrorAction SilentlyContinue | Select-Object -Last 10
Write-Host '--- kb.err (tail) ---'
Get-Content $errLog -ErrorAction SilentlyContinue | Select-Object -Last 10

