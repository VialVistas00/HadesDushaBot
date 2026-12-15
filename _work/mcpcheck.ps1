$ErrorActionPreference = "Continue"
Write-Output "=== MCP 进程是否被 DSH 拉起 ==="
Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*hades_kb_mcp*" } |
    ForEach-Object { Write-Output ("  pid=" + $_.ProcessId + "  " + $_.CommandLine.Substring(0,[Math]::Min(90,$_.CommandLine.Length))) }

Write-Output ""
Write-Output "=== DSH web 日志中的 MCP 信息 ==="
$log = Get-Content "C:\qq-bridge\logs\dshweb.out" -Raw -Encoding UTF8 -ErrorAction SilentlyContinue
if ($log -match "hades") {
    ($log -split "`n") | Where-Object { $_ -match "hades|mcp" } | Select-Object -First 8 | ForEach-Object { Write-Output ("  " + $_) }
} else { Write-Output "  (无 hades/mcp 相关日志)" }

Write-Output ""
Write-Output "=== 知识库被访问的记录（最近）==="
$kbLog = "C:\qq-bridge\logs\kb.log"
$kbTask = Get-ScheduledTask -TaskName "HadesKB" -ErrorAction SilentlyContinue
Write-Output ("  HadesKB 任务状态: " + $(if($kbTask){$kbTask.State}else{"无"}))
$conn = Get-NetTCPConnection -LocalPort 8137 -State Established -ErrorAction SilentlyContinue
Write-Output ("  8137 已建立连接数: " + (($conn | Measure-Object).Count))
$conn | Select-Object -First 5 | ForEach-Object { Write-Output ("    " + $_.LocalAddress + " <-> " + $_.RemoteAddress + ":" + $_.RemotePort) }
