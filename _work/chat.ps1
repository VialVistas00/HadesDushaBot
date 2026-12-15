$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\chat.txt"
$lines = @()

$lines += "=== 所有「工具统一发送」记录（谁在什么时候发了话）==="
$act = Get-Content "C:\qq-bridge\state\qq-activity.log" -Encoding UTF8 -ErrorAction SilentlyContinue
$sends = $act | Where-Object { $_ -match "工具统一发送|工具已发送" } | Select-Object -Last 20
if ($sends) { $lines += $sends } else { $lines += "  (无发送记录)" }

$lines += ""
$lines += "=== bridge.out 里所有「工具统一发送」==="
$b = Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue
$b2 = $b | Where-Object { $_ -match "工具统一发送|工具已发送|已投递" } | Select-Object -Last 20
if ($b2) { $lines += $b2 } else { $lines += "  (无)" }

$lines += ""
$lines += "=== 触发原因统计（bootstrap 是启动自检，不是闲聊）==="
$b | Where-Object { $_ -match "唤醒 group" } | Select-Object -Last 20 | ForEach-Object { $lines += ("  " + $_) }

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
