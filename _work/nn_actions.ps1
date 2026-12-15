$ErrorActionPreference = "Continue"
$path = "C:\NeroNet\data\config\neronet-actions.json"
Write-Output "=== 当前配置 ==="
if (Test-Path $path) {
    Get-Content $path -Raw | ForEach-Object { Write-Output $_ }
} else {
    Write-Output "  (不存在，将创建)"
}

$cfg = @{
    profiles = @("qqbridge", "message-read", "group-admin", "group-notice", "requests")
    extraActions = @("get_group_list", "get_friend_list", "get_stranger_info", "get_group_member_info", "get_group_member_list")
}
$json = $cfg | ConvertTo-Json -Depth 5
Set-Content -Path $path -Value $json -Encoding UTF8
Write-Output ""
Write-Output "=== 写入后 ==="
Get-Content $path -Raw
