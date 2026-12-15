$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\setmode-result.txt"
$lines = @()

# 1) 写 state/mode.json
$modeFile = "C:\qq-bridge\state\mode.json"
$json = '{"mode":"reserved2"}'
Set-Content -Path $modeFile -Value $json -Encoding UTF8
Write-Output ("mode_file=" + (Get-Content $modeFile -Raw))

# 2) 也写进 config.json（有些版本从 config 读）
$cfgPath = "C:\qq-bridge\config.json"
$raw = Get-Content $cfgPath -Raw -Encoding UTF8
$cfg = $raw | ConvertFrom-Json
$cfg | Add-Member -NotePropertyName mode -NotePropertyValue "reserved2" -Force
($cfg | ConvertTo-Json -Depth 12) | Set-Content -Path $cfgPath -Value -Encoding UTF8
Write-Output "mode_in_config=reserved2"

# 3) 重启 bridge（DSH 不动，token 不变）
Stop-ScheduledTask -TaskName "QqBridge" -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2
Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*bridge.js*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 2

Remove-Item "C:\qq-bridge\logs\bridge.out" -Force -ErrorAction SilentlyContinue
Start-ScheduledTask -TaskName "QqBridge"
Start-Sleep -Seconds 30

$lines += "=== 重启后日志 ==="
$lines += (Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue | Select-Object -First 20)

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
