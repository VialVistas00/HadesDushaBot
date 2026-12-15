$ErrorActionPreference = "Continue"
$tok = "OfeU1Qmb9aZjw690nyKN0bAX8hIV4BXOUsWl4VsQKEI"

Write-Output "=== bridge 日志尾部 ==="
Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue | Select-Object -Last 12 | ForEach-Object { Write-Output ("  " + $_) }

Write-Output ""
Write-Output "=== 群消息历史（找机器人回复）==="
$r = & curl.exe -s --max-time 15 -H "Authorization: Bearer $tok" "http://127.0.0.1:3000/get_group_msg_history?group_id=433850751&count=6" 2>&1
$j = $r | ConvertFrom-Json -ErrorAction SilentlyContinue
if ($j -and $j.data) {
    foreach ($m in $j.data.messages) {
        $txt = ""
        foreach ($s in $m.message) { if ($s.type -eq "text") { $txt += $s.data.text } }
        if ($txt.Trim()) {
            Write-Output ("  [" + $m.user_id + "] " + $txt.Substring(0,[Math]::Min(120,$txt.Length)))
        }
    }
} else { Write-Output ("  " + $r.Substring(0,[Math]::Min(200,$r.Length))) }
