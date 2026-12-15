$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\t1-result.txt"
$lines = @()

$lines += "=== bridge 日志 ==="
$b = Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue
if ($b) { $lines += $b } else { $lines += "(空)" }

$lines += ""
$lines += "=== 知识库访问日志 ==="
$kb = Get-Content "D:\hades-kb\_logs\kb.err" -Tail 15 -ErrorAction SilentlyContinue
if ($kb) { $lines += $kb } else { $lines += "(无)" }

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
