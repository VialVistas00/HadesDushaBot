$ErrorActionPreference = "Continue"
Write-Output "=== 计划任务 ==="
foreach ($t in @("HadesKB","NeroNet","DshWeb","QqBridge")) {
    $task = Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
    if ($task) { Write-Output ("  " + $t + " : " + $task.State) } else { Write-Output ("  " + $t + " : 无") }
}
Write-Output ""
Write-Output "=== 端口 ==="
foreach ($p in @(8137,3080,3000,3001,3100)) {
    $c = & netstat -ano | Select-String (":" + $p + "\s")
    if ($c) { Write-Output ("  " + $p + " LISTEN") } else { Write-Output ("  " + $p + " -") }
}
Write-Output ""
Write-Output "=== bridge 日志尾部 ==="
Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue | Select-Object -Last 12 | ForEach-Object { Write-Output ("  " + $_) }
