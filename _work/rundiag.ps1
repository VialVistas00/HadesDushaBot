$ErrorActionPreference = "Continue"

# 同步到 profile node_modules
$src = "C:\qq-bridge\plugins\qq-agent-presets\qq-tool-restrict.mjs"
$dst = "C:\Users\HPCT\.dsh\profiles\node_modules\qq-agent-presets\qq-tool-restrict.mjs"
Copy-Item $src $dst -Force
Write-Output "synced_to_profile"

# 清空诊断日志
Remove-Item "C:\qq-bridge\state\tool-restrict.log" -Force -ErrorAction SilentlyContinue

# 重启 DshWeb + QqBridge
foreach ($t in @("QqBridge","DshWeb")) { Stop-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 3
Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*bridge.js*" -or $_.CommandLine -like "*cli.js*web*" -or $_.CommandLine -like "*hades_kb_mcp*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 3

Remove-Item "C:\qq-bridge\logs\dshweb.out","C:\qq-bridge\logs\bridge.out" -Force -ErrorAction SilentlyContinue

Start-ScheduledTask -TaskName "DshWeb"
Start-Sleep -Seconds 40
$tokLine = Get-Content "C:\qq-bridge\logs\dshweb.out" -ErrorAction SilentlyContinue | Select-String "token="
$newTok = $null
if ($tokLine) {
    Write-Output ("  " + $tokLine.Line)
    $m = [regex]::Match($tokLine.Line, "token=(\S+)")
    if ($m.Success) {
        $newTok = $m.Groups[1].Value
        $cfgPath = "C:\qq-bridge\config.json"
        $c = Get-Content $cfgPath -Raw -Encoding UTF8
        $c = $c -replace '"authToken":\s*"[^"]*"', ('"authToken": "' + $newTok + '"')
        Set-Content -Path $cfgPath -Value $c -Encoding UTF8
        Write-Output ("  token_updated")
    }
}

Start-ScheduledTask -TaskName "QqBridge"
Write-Output "waiting 45s for restrict report..."
Start-Sleep -Seconds 45

Write-Output ""
Write-Output "=== tool-restrict 诊断 ==="
Get-Content "C:\qq-bridge\state\tool-restrict.log" -ErrorAction SilentlyContinue | ForEach-Object { Write-Output ("  " + $_) }
