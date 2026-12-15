$ErrorActionPreference = "Continue"
Write-Output "=== 端口监听详情 ==="
foreach ($port in @(5099,5100,3000,3001)) {
    Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue |
        ForEach-Object { Write-Output ("  " + $port + " -> " + $_.LocalAddress + " pid=" + $_.OwningProcess) }
}

Write-Output ""
Write-Output "=== curl 测试 5100 ==="
$out = & curl.exe -s --max-time 8 "http://127.0.0.1:5100/status" 2>&1
Write-Output ("  [" + $out + "]")

Write-Output ""
Write-Output "=== curl 测试 3000 ==="
$out2 = & curl.exe -s --max-time 8 "http://127.0.0.1:3000/get_login_info" 2>&1
Write-Output ("  [" + $out2 + "]")

Write-Output ""
Write-Output "=== supervisor 日志尾部 ==="
$logs = Get-ChildItem "C:\NeroNet\data\supervisor-*.log" -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1
if ($logs) {
    Write-Output ("  file=" + $logs.Name)
    Get-Content $logs.FullName -Tail 15 -ErrorAction SilentlyContinue | ForEach-Object { Write-Output ("  " + $_) }
}
