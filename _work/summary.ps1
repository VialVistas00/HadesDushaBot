$ErrorActionPreference = "Continue"
Write-Output "--- 计划任务 ---"
foreach ($t in @("HadesKB","NeroNet","DshWeb","QqBridge")) {
    $task = Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
    if ($task) { Write-Output ("  " + $t + " : " + $task.State) } else { Write-Output ("  " + $t + " : 无") }
}
Write-Output "--- 关键端口 ---"
foreach ($p in @(8137,3080,3000,3001,3100)) {
    $c = & netstat -ano | Select-String (":" + $p + "\s") | Select-Object -First 1
    if ($c) { Write-Output ("  " + $p + " LISTEN") } else { Write-Output ("  " + $p + " -") }
}
Write-Output "--- 知识库健康 ---"
& curl.exe -s --max-time 5 "http://127.0.0.1:8137/health" 2>&1 | ForEach-Object { Write-Output ("  " + $_) }
Write-Output "--- MCP 进程 ---"
Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -like "*hades_kb_mcp*" } | ForEach-Object { Write-Output ("  mcp pid=" + $_.ProcessId) }
