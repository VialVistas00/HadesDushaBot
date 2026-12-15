# Enable LAN access for Hades KB API on port 8137 (ASCII only)
# Binds service to 0.0.0.0 and opens firewall for the private subnet.

$ErrorActionPreference = 'Continue'
$PORT = 8137
$RULE = 'HadesKB-API-8137'

# 1) Firewall rule (inbound TCP 8137, private + domain profiles only)
$existing = Get-NetFirewallRule -DisplayName $RULE -ErrorAction SilentlyContinue
if ($existing) {
    Write-Host "[SKIP] firewall rule already exists: $RULE"
} else {
    New-NetFirewallRule -DisplayName $RULE -Direction Inbound -Action Allow `
        -Protocol TCP -LocalPort $PORT -Profile Private,Domain `
        -Description 'Hades knowledge base HTTP API (token required)' | Out-Null
    Write-Host "[OK] firewall rule created: $RULE"
}

Get-NetFirewallRule -DisplayName $RULE -ErrorAction SilentlyContinue |
    Select-Object DisplayName, Enabled, Direction, Action, Profile |
    Format-Table -AutoSize | Out-String -Width 80 | Write-Host

# 2) Stop current instance
Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like '*hades_kb_server*' } |
    ForEach-Object {
        Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue
        Write-Host "[stop] pid $($_.ProcessId)"
    }
Start-Sleep -Seconds 2

# 3) Start bound to 0.0.0.0
$KB_DIR = 'D:\数据文件\项目\Hades杜莎bot\hades-kb'
$LOG_DIR = 'D:\数据文件\项目\Hades杜莎bot\_work'
if (-not (Test-Path $LOG_DIR)) { New-Item -ItemType Directory -Force -Path $LOG_DIR | Out-Null }

$env:PYTHONIOENCODING = 'utf-8'
Start-Process -FilePath 'python' `
    -ArgumentList @('-u', (Join-Path $KB_DIR 'hades_kb_server.py'),
                    '--host', '0.0.0.0', '--port', "$PORT", '--token', 'localdev') `
    -WorkingDirectory $KB_DIR -WindowStyle Hidden `
    -RedirectStandardOutput (Join-Path $LOG_DIR 'kb.out') `
    -RedirectStandardError  (Join-Path $LOG_DIR 'kb.err')

for ($i = 1; $i -le 30; $i++) {
    Start-Sleep -Seconds 1
    try {
        $r = Invoke-WebRequest -Uri "http://127.0.0.1:$PORT/health" -UseBasicParsing -TimeoutSec 2
        if ($r.StatusCode -eq 200) { Write-Host "[OK] listening on 0.0.0.0:$PORT (${i}s)"; break }
    } catch { }
}

# 4) Verify binding
Get-NetTCPConnection -LocalPort $PORT -State Listen -ErrorAction SilentlyContinue |
    Select-Object LocalAddress, LocalPort | Format-Table -AutoSize | Out-String -Width 50 | Write-Host

# 5) Verify from LAN IP
try {
    $r = Invoke-WebRequest -Uri "http://10.60.238.235:$PORT/health" -UseBasicParsing -TimeoutSec 5
    Write-Host "[OK] LAN access works: http://10.60.238.235:$PORT"
} catch {
    Write-Host "[WARN] LAN IP not reachable from local test: $($_.Exception.Message)"
}
