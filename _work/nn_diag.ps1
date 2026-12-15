$ErrorActionPreference = "Continue"
Write-Output "=== 进程 ==="
Get-Process node -ErrorAction SilentlyContinue | Select-Object Id,ProcessName | ForEach-Object { Write-Output ("  node pid=" + $_.Id) }
$n = (Get-Process node -ErrorAction SilentlyContinue | Measure-Object).Count
Write-Output ("node_count=" + $n)

Write-Output ""
Write-Output "=== startup-result.json ==="
Get-Content "C:\NeroNet\data\startup-result.json" -ErrorAction SilentlyContinue | Select-Object -First 20 | ForEach-Object { Write-Output $_ }

Write-Output ""
Write-Output "=== err 日志 ==="
Get-Content "C:\NeroNet\data\supervisor-20261125-160959.err.log" -Tail 20 -ErrorAction SilentlyContinue | ForEach-Object { Write-Output $_ }

Write-Output ""
Write-Output "=== out 日志 ==="
$outFile = Get-ChildItem "C:\NeroNet\data\supervisor-*out.log" -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1
if ($outFile) { Get-Content $outFile.FullName -Tail 20 | ForEach-Object { Write-Output $_ } }
