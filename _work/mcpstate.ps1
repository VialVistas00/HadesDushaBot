$ErrorActionPreference = "Continue"

Write-Output "=== MCP 进程 ==="
Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*hades_kb_mcp*" -or $_.CommandLine -like "*mcp*client*" } |
    ForEach-Object {
        Write-Output ("  pid=" + $_.ProcessId + " parent=" + $_.ParentProcessId)
        Write-Output ("    " + $_.CommandLine.Substring(0, [Math]::Min(140, $_.CommandLine.Length)))
    }

Write-Output ""
Write-Output "=== 所有 python 进程 ==="
Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue |
    ForEach-Object { Write-Output ("  pid=" + $_.ProcessId + "  " + $_.CommandLine.Substring(0, [Math]::Min(100, $_.CommandLine.Length))) }

Write-Output ""
Write-Output "=== dump 里 mcp 相关段落 ==="
$dump = Get-Content "C:\Users\HPCT\dumpcfg.txt" -Raw -Encoding UTF8
$idx = $dump.IndexOf("mcp-hades-kb")
if ($idx -ge 0) {
    $start = [Math]::Max(0, $idx - 200)
    $len = [Math]::Min(900, $dump.Length - $start)
    Write-Output $dump.Substring($start, $len)
}

Write-Output ""
Write-Output "=== dump 里 tool 相关插件 ==="
($dump -split "`n") | Select-String -Pattern "^\s*- id: tool" | ForEach-Object { Write-Output ("  " + $_.Line.Trim()) }
