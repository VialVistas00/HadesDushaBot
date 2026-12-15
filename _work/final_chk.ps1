$ErrorActionPreference = "Continue"
$tok = "OfeU1Qmb9aZjw690nyKN0bAX8hIV4BXOUsWl4VsQKEI"

Write-Output "=== bridge 日志 ==="
Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue | Select-Object -Last 10 | ForEach-Object { Write-Output ("  " + $_) }

Write-Output ""
Write-Output "=== 知识库是否被访问（MCP 调用痕迹）==="
& netstat -ano | Select-String ":8137" | Select-Object -First 3 | ForEach-Object { Write-Output ("  " + $_.Line.Trim()) }

Write-Output ""
Write-Output "=== 机器人最近的群消息 ==="
$r = & curl.exe -s --max-time 15 -H "Authorization: Bearer $tok" "http://127.0.0.1:3000/get_group_msg_history?group_id=433850751&count=4" 2>&1
$j = $r | ConvertFrom-Json -ErrorAction SilentlyContinue
if ($j -and $j.data) {
    foreach ($m in $j.data.messages) {
        $txt = ""
        foreach ($seg in $m.message) { if ($seg.type -eq "text") { $txt += $seg.data.text } }
        if ($txt.Trim() -and $m.user_id -eq "3040423776") {
            Write-Output ("  [BOT] " + $txt)
        }
    }
}
