$ErrorActionPreference = "Continue"
# 备份并清空用量记录，便于判断新 turn 用的是哪家
$u = "C:\qq-bridge\state\token-usage.jsonl"
if (Test-Path $u) {
    Copy-Item $u "C:\qq-bridge\state\token-usage.bak" -Force
    Clear-Content $u
}
Write-Output "usage_cleared"
