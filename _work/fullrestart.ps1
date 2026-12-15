$ErrorActionPreference = "Continue"

Write-Output "=== 停止 QqBridge + DshWeb ==="
foreach ($t in @("QqBridge","DshWeb")) { Stop-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 3

Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*bridge.js*" -or $_.CommandLine -like "*cli.js*web*" -or $_.CommandLine -like "*hades_kb_mcp*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue; Write-Output ("  killed " + $_.ProcessId) }
Start-Sleep -Seconds 3

Remove-Item "C:\qq-bridge\logs\dshweb.out","C:\qq-bridge\logs\bridge.out" -Force -ErrorAction SilentlyContinue

Write-Output "=== 启动 DshWeb ==="
Start-ScheduledTask -TaskName "DshWeb"
Start-Sleep -Seconds 40
$tokLine = Get-Content "C:\qq-bridge\logs\dshweb.out" -ErrorAction SilentlyContinue | Select-String "token="
if ($tokLine) { Write-Output ("  " + $tokLine.Line) }

# 提取新 token 并更新配置
$m = [regex]::Match($tokLine.Line, "token=(\S+)")
if ($m.Success) {
    $newTok = $m.Groups[1].Value
    $cfgPath = "C:\qq-bridge\config.json"
    $c = Get-Content $cfgPath -Raw -Encoding UTF8
    $c = $c -replace '"authToken":\s*"[^"]*"', ('"authToken": "' + $newTok + '"')
    Set-Content -Path $cfgPath -Value $c -Encoding UTF8
    Write-Output ("  token_updated=" + $newTok)
}

Write-Output "=== 启动 QqBridge ==="
Start-ScheduledTask -TaskName "QqBridge"
Start-Sleep -Seconds 35

Write-Output ""
Write-Output "=== bridge 日志 ==="
Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue | Select-Object -First 20 | ForEach-Object { Write-Output ("  " + $_) }
