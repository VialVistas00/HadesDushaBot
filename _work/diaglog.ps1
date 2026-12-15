$ErrorActionPreference = "Continue"

Write-Output "=== 找 qq-tool-restrict 诊断文件 ==="
$cands = @(
    "C:\qq-bridge\state\qq-tool-restrict.log",
    "C:\qq-bridge\logs\qq-tool-restrict.log",
    "C:\Users\HPCT\.dsh\qq-tool-restrict.log"
)
foreach ($c in $cands) {
    if (Test-Path $c) { Write-Output ("  [有] " + $c); Get-Content $c -Tail 20 | ForEach-Object { Write-Output ("      " + $_) } }
}

Write-Output ""
Write-Output "=== 搜全部 .log ==="
Get-ChildItem "C:\qq-bridge" -Filter "*.log" -Recurse -ErrorAction SilentlyContinue | Select-Object -First 10 | ForEach-Object { Write-Output ("  " + $_.FullName + "  " + $_.Length + "B") }

Write-Output ""
Write-Output "=== 搜 restrict 字样日志 ==="
Get-ChildItem "C:\qq-bridge\logs","C:\qq-bridge\state" -File -ErrorAction SilentlyContinue |
    ForEach-Object {
        $c = Get-Content $_.FullName -Raw -ErrorAction SilentlyContinue
        if ($c -match "restrict|qq-tool") {
            Write-Output ("  [匹配] " + $_.FullName)
            ($c -split "`n") | Where-Object { $_ -match "restrict" } | Select-Object -First 5 | ForEach-Object { Write-Output ("      " + $_) }
        }
    }
