$ErrorActionPreference = "Continue"
$cfgPath = "C:\qq-bridge\config.json"
$c = Get-Content $cfgPath -Raw -Encoding UTF8

$c = $c -replace '"provider":\s*"[^"]*"', '"provider": "packyapi"'
$c = $c -replace '"model":\s*"[^"]*"', '"model": "deepseek-v4-flash"'
Set-Content -Path $cfgPath -Value $c -Encoding UTF8
Write-Output "config_updated"

$test = Get-Content $cfgPath -Raw | ConvertFrom-Json
Write-Output ("  provider=" + $test.dsh.provider)
Write-Output ("  model=" + $test.dsh.model)
Write-Output ("  preset=" + $test.agentPreset)
Write-Output ("  groups=" + ($test.allow.groups -join ","))

# 重启 bridge
Write-Output ""
Write-Output "=== 重启 bridge ==="
Stop-ScheduledTask -TaskName "QqBridge" -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2
Get-CimInstance Win32_Process -Filter "Name='node.exe'" -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*bridge.js*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 2
Remove-Item "C:\qq-bridge\logs\bridge.out" -Force -ErrorAction SilentlyContinue
Start-ScheduledTask -TaskName "QqBridge"
Write-Output "waiting 30s..."
Start-Sleep -Seconds 30
Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue | Select-Object -First 15 | ForEach-Object { Write-Output ("  " + $_) }
