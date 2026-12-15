$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\done.txt"
$lines = @()

# 语法检查
$f = "C:\qq-bridge\src\bridge.js"
& "C:\Program Files\nodejs\node.exe" --check $f 2>&1 | Out-String | ForEach-Object { $lines += ("  node --check: " + $_.Trim()) }
$lines += ("  exit = " + $LASTEXITCODE)

if ($LASTEXITCODE -ne 0) {
    Set-Content -Path $out -Value $lines -Encoding UTF8
    Write-Output "SYNTAX_FAIL"
    exit 1
}

# 重启
foreach ($t in @("QqBridge","DshWeb")) { Stop-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 3
Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*bridge.js*" -or $_.CommandLine -like "*cli.js*web*" -or $_.CommandLine -like "*mcp-onebot*" -or $_.CommandLine -like "*hades_kb_mcp*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 4

# 清掉两个群的会话（强制用新人格重建）
$stateDir = "C:\qq-bridge\state"
$bak = "C:\qq-bridge\state\.bak4-" + (Get-Date -Format "HHmmss")
New-Item -ItemType Directory -Force -Path $bak | Out-Null
foreach ($n in @("sessions.json","social-v2.json","delivery-cursors.json")) {
    $fp = Join-Path $stateDir $n
    if (Test-Path $fp) { Move-Item $fp (Join-Path $bak $n) -Force -ErrorAction SilentlyContinue }
}

Remove-Item "C:\qq-bridge\logs\dshweb.out","C:\qq-bridge\logs\bridge.out" -Force -ErrorAction SilentlyContinue

Start-ScheduledTask -TaskName "DshWeb"
Start-Sleep -Seconds 45
$tl = Get-Content "C:\qq-bridge\logs\dshweb.out" -ErrorAction SilentlyContinue | Select-String "token="
if ($tl) {
    $m = [regex]::Match($tl.Line, "token=(\S+)")
    if ($m.Success) {
        $c = Get-Content "C:\qq-bridge\config.json" -Raw -Encoding UTF8
        $c = $c -replace '"authToken":\s*"[^"]*"', ('"authToken": "' + $m.Groups[1].Value + '"')
        [System.IO.File]::WriteAllText("C:\qq-bridge\config.json", $c, [System.Text.UTF8Encoding]::new($false))
    }
}

Start-ScheduledTask -TaskName "QqBridge"
Start-Sleep -Seconds 30

$lines += ""
$lines += "=== 状态 ==="
foreach ($t in @("HadesKB","NeroNet","DshWeb","QqBridge")) {
    $x = Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
    $lines += ("  " + $t + " = " + $(if($x){$x.State}else{"missing"}))
}
$lines += ""
$lines += "=== MCP ==="
Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*mcp-onebot*" -or $_.CommandLine -like "*hades_kb_mcp*" } |
    ForEach-Object { $lines += ("  " + $_.CommandLine.Substring(0,[Math]::Min(90,$_.CommandLine.Length))) }
$lines += ""
$lines += "=== 日志 ==="
$lines += (Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue | Select-Object -First 12)

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
