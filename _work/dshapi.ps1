$ErrorActionPreference = "Continue"
Write-Output "=== GET / on 19387 ==="
$r = & curl.exe -s -i --max-time 8 "http://127.0.0.1:19387/" 2>&1
$r | Select-Object -First 15 | ForEach-Object { Write-Output ("  " + $_) }

Write-Output ""
Write-Output "=== 尝试 API 路径 ==="
foreach ($p in @("/api/health", "/health", "/api/sessions", "/status")) {
    $code = & curl.exe -s -o NUL -w "%{http_code}" --max-time 5 "http://127.0.0.1:19387$p" 2>&1
    Write-Output ("  " + $p + " -> " + $code)
}

Write-Output ""
Write-Output "=== DSH 桌面版命令行 ==="
Get-CimInstance Win32_Process -Filter "Name='DeepSeek Harness.exe'" -ErrorAction SilentlyContinue |
    Select-Object -First 2 | ForEach-Object { Write-Output ("  " + $_.CommandLine.Substring(0,[Math]::Min(160,$_.CommandLine.Length))) }
