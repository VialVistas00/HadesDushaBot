$ErrorActionPreference = "Continue"
$log = Get-Content "C:\qq-bridge\logs\bridge.out" -Raw -Encoding UTF8 -ErrorAction SilentlyContinue
Write-Output ("log_size=" + $log.Length)
Write-Output ""
Write-Output "=== 搜工具调用痕迹 ==="
foreach ($kw in @("mcp__", "hades-kb", "tool_use", "工具", "调用")) {
    $n = ([regex]::Matches($log, [regex]::Escape($kw))).Count
    Write-Output ("  " + $kw + " : " + $n + " 次")
}
Write-Output ""
Write-Output "=== DSH 事件流帧数统计 ==="
$frames = ([regex]::Matches($log, "DSH 事件流已结束（本次收到 (\d+) 帧）"))
foreach ($f in $frames) { Write-Output ("  " + $f.Groups[1].Value + " 帧") }
