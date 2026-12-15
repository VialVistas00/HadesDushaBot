$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\reset433.txt"
$lines = @()

# 用控制台 API 停用 433850751 的会话映射
$consoleToken = (Get-Content "C:\qq-bridge\state\console-token" -Raw).Trim()
$lines += ("consoleToken_len = " + $consoleToken.Length)

# 先看看控制台有哪些接口
$r = & curl.exe -s --max-time 8 -H "X-Console-Token: $consoleToken" "http://127.0.0.1:3100/api/state" 2>&1
$lines += ("/api/state => " + $r.Substring(0, [Math]::Min(400, $r.Length)))

$lines += ""
$lines += "=== 检查两个群的会话策略是否一致 ==="
$cfg = Get-Content "C:\qq-bridge\config.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$lines += ("  socialV2.agentPreset = " + $cfg.socialV2.agentPreset)
$lines += ("  agentPreset = " + $cfg.agentPreset)

# 看 state 里 sessions 映射
$stateFile = "C:\qq-bridge\state\state.json"
if (Test-Path $stateFile) {
    $st = Get-Content $stateFile -Raw -Encoding UTF8 | ConvertFrom-Json
    $lines += ""
    $lines += "=== state.json sessions ==="
    if ($st.sessions) {
        $st.sessions.PSObject.Properties | ForEach-Object { $lines += ("  " + $_.Name + " -> " + $_.Value) }
    }
    $lines += ""
    $lines += "=== state.json sessionPolicies ==="
    if ($st.sessionPolicies) {
        $st.sessionPolicies.PSObject.Properties | ForEach-Object { $lines += ("  " + $_.Name + " -> " + $_.Value) }
    }
} else {
    $lines += "  state.json 不存在"
    Get-ChildItem "C:\qq-bridge\state" -File | ForEach-Object { $lines += ("  " + $_.Name) }
}

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
