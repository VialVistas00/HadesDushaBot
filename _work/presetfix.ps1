$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\presetfix.txt"
$lines = @()

$cfgPath = "C:\qq-bridge\config.json"
$raw = Get-Content $cfgPath -Raw -Encoding UTF8
$cfg = $raw | ConvertFrom-Json

# socialV2.agentPreset 显式设为 hades-qa
$cfg.socialV2 | Add-Member -NotePropertyName agentPreset -NotePropertyValue "hades-qa" -Force
# 顶层也再确认一次
$cfg.agentPreset = "hades-qa"

($cfg | ConvertTo-Json -Depth 12) | Set-Content -Path $cfgPath -Value -Encoding UTF8

$test = Get-Content $cfgPath -Raw | ConvertFrom-Json
$lines += "agentPreset = " + $test.agentPreset
$lines += "socialV2.agentPreset = " + $test.socialV2.agentPreset
$lines += "mode = " + $test.mode
$lines += "socialV2.wake.recommendedAtMention = " + $test.socialV2.wake.recommendedAtMention
$lines += "socialV2.wake.recommendedNameMention = " + $test.socialV2.wake.recommendedNameMention
$lines += "socialV2.wake.recommendedQuestion = " + $test.socialV2.wake.recommendedQuestion

# 重启
Stop-ScheduledTask -TaskName "QqBridge" -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2
Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*bridge.js*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 2
Remove-Item "C:\qq-bridge\logs\bridge.out" -Force -ErrorAction SilentlyContinue
Start-ScheduledTask -TaskName "QqBridge"
Start-Sleep -Seconds 30

$lines += ""
$lines += "=== 重启日志 ==="
$lines += (Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue | Select-Object -First 18)

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
