$ErrorActionPreference = "Continue"
Write-Output "=== DSH 启动日志里 MCP 相关 ==="
$log = Get-Content "C:\qq-bridge\logs\dshweb.out" -Raw -Encoding UTF8 -ErrorAction SilentlyContinue
if ($log) {
    ($log -split "`n") | Where-Object { $_ -match "mcp|MCP|hades|tool" } | Select-Object -First 10 | ForEach-Object { Write-Output ("  " + $_) }
} else { Write-Output "  (日志为空)" }

Write-Output ""
Write-Output "=== MCP 进程的输出（如果被重定向）==="
Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*hades_kb_mcp*" } |
    ForEach-Object { Write-Output ("  pid=" + $_.ProcessId + " parent=" + $_.ParentProcessId) }

Write-Output ""
Write-Output "=== 测试 MCP 服务器本身能否启动 ==="
$py = "C:\Users\HPCT\tools\python\python.exe"
$mcp = "D:\hades-kb\tools\hades_kb_mcp.py"
$test = '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' + "`n" + '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}'
$test | Set-Content "C:\Users\HPCT\mcptest.jsonl" -Encoding ASCII
$out = Get-Content "C:\Users\HPCT\mcptest.jsonl" | & $py $mcp 2>&1
$out | Select-Object -First 3 | ForEach-Object { Write-Output ("  " + $_.Substring(0,[Math]::Min(200,$_.Length))) }
