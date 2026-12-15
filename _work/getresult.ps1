$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\test-result.txt"
$lines = @()

$lines += "=== KB 访问日志 ==="
$kb = Get-Content "D:\hades-kb\_logs\kb.err" -Tail 15 -ErrorAction SilentlyContinue
if ($kb) { $lines += $kb } else { $lines += "(无访问记录)" }

$lines += ""
$lines += "=== bridge 日志尾部 ==="
$b = Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue | Select-Object -Last 15
if ($b) { $lines += $b } else { $lines += "(空)" }

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "written"
