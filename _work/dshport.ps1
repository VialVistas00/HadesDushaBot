$ErrorActionPreference = "Continue"
Write-Output "=== DSH 相关进程的监听端口 ==="
$dshPids = Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.ProcessName -like "*DeepSeek*" } | Select-Object -ExpandProperty Id
Write-Output ("DSH pids: " + ($dshPids -join ", "))
& netstat -ano | Select-String "LISTENING" | ForEach-Object {
    $line = $_.Line.Trim()
    $parts = $line -split "\s+"
    $pid_ = $parts[-1]
    if ($dshPids -contains [int]$pid_) { Write-Output ("  " + $line) }
}

Write-Output ""
Write-Output "=== 测试 53700 ==="
$r = & curl.exe -s -o NUL -w "%{http_code}" --max-time 5 "http://127.0.0.1:53700/" 2>&1
Write-Output ("  http_code=" + $r)

Write-Output ""
Write-Output "=== DSH 配置里的端口 ==="
$cfgFiles = Get-ChildItem "C:\Users\HPCT\.dsh" -Recurse -Filter "*.yml" -ErrorAction SilentlyContinue | Select-Object -First 5
foreach ($f in $cfgFiles) {
    Write-Output ("  --- " + $f.FullName)
    Select-String -Path $f.FullName -Pattern "port|53700|3080" -ErrorAction SilentlyContinue | Select-Object -First 3 | ForEach-Object { Write-Output ("      " + $_.Line.Trim()) }
}
