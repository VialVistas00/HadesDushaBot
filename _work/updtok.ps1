$ErrorActionPreference = "Continue"
$tok = "svZWNPeMj6zmd34mEwGFW4hf19tSDuQuT9axigLNRlk"

# 1. 更新 config.json 的 token
$cfgPath = "C:\qq-bridge\config.json"
$c = Get-Content $cfgPath -Raw -Encoding UTF8
$c = $c -replace '"authToken":\s*"[^"]*"', ('"authToken": "' + $tok + '"')
Set-Content -Path $cfgPath -Value $c -Encoding UTF8
Write-Output "token_updated"

# 2. 验证 DSH API
Write-Output ""
Write-Output "=== DSH API 测试 ==="
$hdr = @("Authorization: Bearer $tok")
$r = & curl.exe -s -o NUL -w "%{http_code}" --max-time 8 -H "Authorization: Bearer $tok" "http://127.0.0.1:3080/api/health" 2>&1
Write-Output ("  /api/health -> " + $r)

# 3. 预设是否加载成功（看日志有无报错）
Write-Output ""
Write-Output "=== 启动日志（查 preset 报错）==="
$log = Get-Content "C:\qq-bridge\logs\dshweb.out" -Raw -ErrorAction SilentlyContinue
if ($log -match "hades-qa") { Write-Output "  [OK] 日志提到 hades-qa" } else { Write-Output "  (日志未提预设，正常)" }
if ($log -match "error|Error|failed|invalid") {
    Write-Output "  [警告] 有错误:"
    ($log -split "`n") | Where-Object { $_ -match "error|Error|failed|invalid" } | Select-Object -First 5 | ForEach-Object { Write-Output ("    " + $_) }
} else {
    Write-Output "  [OK] 无错误"
}
